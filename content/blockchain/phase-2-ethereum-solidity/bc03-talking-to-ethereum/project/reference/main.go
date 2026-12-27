// paywatch: which orders of the shop have really been paid in USDC, and which ones may be shipped.
//
//	paywatch RPC_URL ORDERS.json [--json]
package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"math/big"
	"net/http"
	"os"
	"strconv"
	"strings"
	"time"
)

const (
	mainnet  = 1
	usdc     = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48" // Circle's official address on Ethereum mainnet
	transfer = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
	decimals = "0x313ce567" // the first 4 bytes of keccak256("decimals()")
	maxRange = 500
)

type Node struct {
	url    string
	nextID int
	client *http.Client
	sleep  func(time.Duration)
}

type rpcError struct {
	Message string `json:"message"`
}

func (n *Node) call(result any, method string, params ...any) error {
	n.nextID++
	body, _ := json.Marshal(map[string]any{"jsonrpc": "2.0", "id": n.nextID, "method": method, "params": params})
	for attempt := 0; ; attempt++ {
		resp, err := n.client.Post(n.url, "application/json", bytes.NewReader(body))
		if err != nil {
			return fmt.Errorf("I could not reach the node: %w", err)
		}
		data, err := io.ReadAll(resp.Body)
		resp.Body.Close()
		if resp.StatusCode == http.StatusTooManyRequests && attempt < 4 {
			n.sleep(time.Duration(200<<attempt) * time.Millisecond)
			continue
		}
		if err != nil || resp.StatusCode != http.StatusOK {
			return fmt.Errorf("the node answered HTTP %d", resp.StatusCode)
		}
		var answer struct {
			Result json.RawMessage `json:"result"`
			Error  *rpcError       `json:"error"`
		}
		if err := json.Unmarshal(data, &answer); err != nil {
			return fmt.Errorf("the node sent something that is not JSON")
		}
		if answer.Error != nil {
			return fmt.Errorf("the node refused %s: %s", method, answer.Error.Message)
		}
		return json.Unmarshal(answer.Result, result)
	}
}

func quantity(q string) (*big.Int, error) {
	if !strings.HasPrefix(q, "0x") || len(q) < 3 {
		return nil, fmt.Errorf("not a hex quantity: %q", q)
	}
	v, ok := new(big.Int).SetString(q[2:], 16)
	if !ok {
		return nil, fmt.Errorf("not a hex quantity: %q", q)
	}
	return v, nil
}

func small(q string) (int64, error) {
	v, err := quantity(q)
	if err != nil {
		return 0, err
	}
	if !v.IsInt64() {
		return 0, fmt.Errorf("too large: %s", q)
	}
	return v.Int64(), nil
}

func topicFor(address string) string {
	return "0x" + strings.Repeat("0", 24) + strings.ToLower(address[2:])
}

// units turns "25.5" into 25500000 for 6 decimals, with no floats and no rounding.
func units(text string, dec int) (*big.Int, error) {
	whole, frac, _ := strings.Cut(text, ".")
	if whole == "" || strings.Trim(whole+frac, "0123456789") != "" || len(frac) > dec && strings.Trim(frac[dec:], "0") != "" {
		return nil, fmt.Errorf("%s cannot be paid in units of 10^-%d", text, dec)
	}
	if len(frac) > dec {
		frac = frac[:dec]
	}
	v, _ := new(big.Int).SetString(whole+frac+strings.Repeat("0", dec-len(frac)), 10)
	if v.Sign() <= 0 {
		return nil, fmt.Errorf("%s is not an amount above zero", text)
	}
	return v, nil
}

func show(v *big.Int, dec int) string {
	s := v.String()
	if len(s) <= dec {
		s = strings.Repeat("0", dec-len(s)+1) + s
	}
	whole, frac := s[:len(s)-dec], strings.TrimRight(s[len(s)-dec:], "0")
	if frac == "" {
		return whole
	}
	return whole + "." + frac
}

type Order struct {
	Order        string `json:"order"`
	Address      string `json:"address"`
	Amount       string `json:"amount"`
	CreatedBlock *int64 `json:"created_block"`
}

type Log struct {
	Address     string   `json:"address"`
	Topics      []string `json:"topics"`
	Data        string   `json:"data"`
	BlockNumber string   `json:"blockNumber"`
	BlockHash   string   `json:"blockHash"`
	Removed     bool     `json:"removed"`
}

type Block struct {
	Number string `json:"number"`
	Hash   string `json:"hash"`
}

type Row struct {
	Order     string `json:"order"`
	Finalized string `json:"finalized"`
	Pending   string `json:"pending"`
	Status    string `json:"status"`
	Refund    string `json:"refund"`
}

type Report struct {
	Latest    int64 `json:"latest"`
	Finalized int64 `json:"finalized"`
	Decimals  int   `json:"decimals"`
	Orders    []Row `json:"orders"`
}

var errOrders = errors.New("orders")

func check(n *Node, orders []Order) (Report, error) {
	var r Report
	var chain string
	if err := n.call(&chain, "eth_chainId"); err != nil {
		return r, err
	}
	if id, err := small(chain); err != nil || id != mainnet {
		return r, errors.New("this node is not on Ethereum mainnet")
	}
	var dec string
	if err := n.call(&dec, "eth_call", map[string]string{"to": usdc, "data": decimals}, "latest"); err != nil {
		return r, err
	}
	d, err := small(dec)
	if err != nil || d < 0 || d > 36 {
		return r, errors.New("the token did not say how many decimals it has")
	}
	r.Decimals = int(d)
	var latest, final Block
	if err := n.call(&latest, "eth_getBlockByNumber", "latest", false); err != nil {
		return r, err
	}
	if err := n.call(&final, "eth_getBlockByNumber", "finalized", false); err != nil {
		return r, err
	}
	if r.Latest, err = small(latest.Number); err != nil {
		return r, err
	}
	if r.Finalized, err = small(final.Number); err != nil {
		return r, err
	}
	canonical := map[int64]string{}
	hashAt := func(h int64) (string, error) {
		if v, ok := canonical[h]; ok {
			return v, nil
		}
		var b *Block
		if err := n.call(&b, "eth_getBlockByNumber", "0x"+strconv.FormatInt(h, 16), false); err != nil {
			return "", err
		}
		if b != nil {
			canonical[h] = strings.ToLower(b.Hash)
		}
		return canonical[h], nil
	}
	for _, o := range orders {
		want, err := units(o.Amount, r.Decimals)
		if err != nil {
			return r, fmt.Errorf("%w: order %s: %v", errOrders, o.Order, err)
		}
		sure, unsure := new(big.Int), new(big.Int)
		for start := *o.CreatedBlock; start <= r.Latest; start += maxRange {
			stop := min(start+maxRange-1, r.Latest)
			var logs []Log
			filter := map[string]any{"fromBlock": "0x" + strconv.FormatInt(start, 16), "toBlock": "0x" + strconv.FormatInt(stop, 16),
				"address": usdc, "topics": []any{transfer, nil, topicFor(o.Address)}}
			if err := n.call(&logs, "eth_getLogs", filter); err != nil {
				return r, err
			}
			for _, l := range logs {
				if l.Removed || strings.ToLower(l.Address) != usdc || len(l.Topics) < 3 || l.Topics[0] != transfer || strings.ToLower(l.Topics[2]) != topicFor(o.Address) {
					continue
				}
				h, err := small(l.BlockNumber)
				if err != nil {
					return r, err
				}
				if canon, err := hashAt(h); err != nil {
					return r, err
				} else if canon != strings.ToLower(l.BlockHash) {
					continue // the node's own chain does not have this block any more
				}
				v, err := quantity(l.Data)
				if err != nil {
					return r, err
				}
				if h <= r.Finalized {
					sure.Add(sure, v)
				} else {
					unsure.Add(unsure, v)
				}
			}
		}
		total := new(big.Int).Add(sure, unsure)
		row := Row{Order: o.Order, Finalized: sure.String(), Pending: unsure.String(), Refund: "0"}
		switch {
		case sure.Cmp(want) >= 0:
			row.Status = "ship"
			row.Refund = new(big.Int).Sub(sure, want).String()
		case total.Cmp(want) >= 0:
			row.Status = "wait"
		case total.Sign() > 0:
			row.Status = "underpaid"
		default:
			row.Status = "unpaid"
		}
		r.Orders = append(r.Orders, row)
	}
	return r, nil
}

func readOrders(path string) ([]Order, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	var orders []Order
	if err := json.Unmarshal(data, &orders); err != nil {
		return nil, err
	}
	for _, o := range orders {
		if len(o.Address) != 42 || !strings.HasPrefix(o.Address, "0x") || strings.Trim(strings.ToLower(o.Address[2:]), "0123456789abcdef") != "" {
			return nil, fmt.Errorf("order %s: not an address", o.Order)
		}
		if o.CreatedBlock == nil || *o.CreatedBlock < 0 {
			return nil, fmt.Errorf("order %s: created_block must be a block number", o.Order)
		}
	}
	return orders, nil
}

var words = map[string]string{"ship": "paid and final: ship it", "wait": "paid, but not final yet: wait about 15 minutes",
	"underpaid": "paid too little: do not ship, ask the customer for the rest", "unpaid": "nothing has arrived"}

func run(argv []string) int {
	asJSON, args := false, []string{}
	for _, a := range argv {
		if a == "--json" {
			asJSON = true
		} else {
			args = append(args, a)
		}
	}
	if len(args) != 2 {
		fmt.Fprintln(os.Stderr, "Usage: paywatch RPC_URL ORDERS.json [--json]")
		return 2
	}
	orders, err := readOrders(args[1])
	if err != nil {
		fmt.Fprintf(os.Stderr, "I could not read the orders: %v. Ship nothing.\n", err)
		return 2
	}
	node := &Node{url: args[0], client: &http.Client{Timeout: 20 * time.Second}, sleep: time.Sleep}
	r, err := check(node, orders)
	if err != nil {
		fmt.Fprintf(os.Stderr, "I could not check the payments: %v. Ship nothing.\n", err)
		return 2
	}
	if asJSON {
		out, _ := json.Marshal(r)
		fmt.Println(string(out))
		return 0
	}
	fmt.Printf("Checked up to block %d; final up to block %d.\n", r.Latest, r.Finalized)
	for _, row := range r.Orders {
		f, _ := new(big.Int).SetString(row.Finalized, 10)
		p, _ := new(big.Int).SetString(row.Pending, 10)
		line := fmt.Sprintf("Order %s: %s USDC, %s.", row.Order, show(new(big.Int).Add(f, p), r.Decimals), words[row.Status])
		if refund, _ := new(big.Int).SetString(row.Refund, 10); refund.Sign() > 0 {
			line += fmt.Sprintf(" The customer paid %s USDC too much: refund it.", show(refund, r.Decimals))
		}
		fmt.Println(line)
	}
	return 0
}

func main() { os.Exit(run(os.Args[1:])) }
