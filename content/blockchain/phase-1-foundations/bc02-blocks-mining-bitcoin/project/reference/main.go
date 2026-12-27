// chaincheck: which blocks are real, which chain is the best one, and which deposits may be credited.
//
//	chaincheck CHAIN.json ADDRESS --now UNIXTIME --confirmations N [--json]
package main

import (
	"bytes"
	"crypto/ed25519"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"math/big"
	"os"
	"sort"
	"strconv"
	"strings"
)

type Input struct {
	Txid  string `json:"txid"`
	Index int    `json:"index"`
	Key   string `json:"key"`
	Sig   string `json:"sig"`
}

type Output struct {
	To    string          `json:"to"`
	Value json.RawMessage `json:"value"`
}

type Tx struct {
	Coinbase *int     `json:"coinbase"`
	Inputs   []Input  `json:"inputs"`
	Outputs  []Output `json:"outputs"`
}

type Block struct {
	Header string `json:"header"`
	Txs    []Tx   `json:"txs"`
}

type Params struct {
	PowLimit  string `json:"pow_limit"`
	Subsidy   int64  `json:"subsidy"`
	Halving   int    `json:"halving"`
	Maturity  int    `json:"maturity"`
	MaxFuture int64  `json:"max_future"`
}

type Chain struct {
	Params Params  `json:"params"`
	Blocks []Block `json:"blocks"`
}

type point struct {
	txid  string
	index int
}

type coin struct {
	to       string
	value    int64
	height   int
	coinbase bool
}

type branch struct {
	height int
	work   *big.Int
	times  []uint32
	utxos  map[point]coin
	spent  map[point]bool
	path   [][]Tx
}

func sha256d(b []byte) []byte {
	first := sha256.Sum256(b)
	second := sha256.Sum256(first[:])
	return second[:]
}

// show writes a hash the way Bitcoin does: the bytes in reverse order.
func show(h []byte) string {
	r := make([]byte, len(h))
	for i := range h {
		r[i] = h[len(h)-1-i]
	}
	return hex.EncodeToString(r)
}

func targetFromBits(bits uint32) *big.Int {
	size, mantissa := bits>>24, bits&0x007fffff
	if bits&0x00800000 != 0 || mantissa == 0 {
		return nil
	}
	t := big.NewInt(int64(mantissa))
	if size <= 3 {
		return t.Rsh(t, uint(8*(3-size)))
	}
	return t.Lsh(t, uint(8*(size-3)))
}

func work(target *big.Int) *big.Int {
	n := new(big.Int).Lsh(big.NewInt(1), 256)
	return n.Div(n, new(big.Int).Add(target, big.NewInt(1)))
}

func value(o Output) (int64, bool) {
	s := string(o.Value)
	if strings.ContainsAny(s, ".eE") {
		return 0, false
	}
	v, err := strconv.ParseInt(s, 10, 64)
	return v, err == nil && v > 0
}

func txBytes(tx Tx) []byte {
	var b strings.Builder
	b.WriteString("tx-v1\n")
	if tx.Coinbase != nil {
		fmt.Fprintf(&b, "coinbase %d\n", *tx.Coinbase)
	}
	for _, i := range tx.Inputs {
		fmt.Fprintf(&b, "in %s %d\n", i.Txid, i.Index)
	}
	for _, o := range tx.Outputs {
		fmt.Fprintf(&b, "out %s %s\n", o.To, string(o.Value))
	}
	return []byte(b.String())
}

func txid(tx Tx) []byte { return sha256d(txBytes(tx)) }

// wtxid covers the signatures too. The header commits to these, so nobody can swap a signature.
func wtxid(tx Tx) []byte {
	b := txBytes(tx)
	for _, i := range tx.Inputs {
		b = append(b, fmt.Sprintf("witness %s %s\n", i.Key, i.Sig)...)
	}
	return sha256d(b)
}

func merkleRoot(ids [][]byte) []byte {
	level := ids
	for len(level) > 1 {
		if len(level)%2 == 1 {
			level = append(level, level[len(level)-1])
		}
		next := make([][]byte, 0, len(level)/2)
		for i := 0; i < len(level); i += 2 {
			next = append(next, sha256d(append(append([]byte{}, level[i]...), level[i+1]...)))
		}
		level = next
	}
	return level[0]
}

func address(keyHex string) string {
	k, err := hex.DecodeString(keyHex)
	if err != nil {
		return ""
	}
	h := sha256.Sum256(k)
	return hex.EncodeToString(h[:20])
}

func signatureOK(keyHex, sigHex string, message []byte) bool {
	k, err1 := hex.DecodeString(keyHex)
	s, err2 := hex.DecodeString(sigHex)
	if err1 != nil || err2 != nil || len(k) != ed25519.PublicKeySize {
		return false
	}
	return ed25519.Verify(ed25519.PublicKey(k), message, s)
}

func applyTransactions(txs []Tx, height int, utxos map[point]coin, spent map[point]bool, p Params) string {
	if len(txs) == 0 || txs[0].Coinbase == nil || *txs[0].Coinbase != height || len(txs[0].Inputs) > 0 {
		return "bad-coinbase"
	}
	for _, t := range txs[1:] {
		if t.Coinbase != nil {
			return "bad-coinbase"
		}
	}
	var fees int64
	for n, tx := range txs {
		if len(tx.Outputs) == 0 {
			return "bad-value"
		}
		var totalOut, totalIn int64
		for _, o := range tx.Outputs {
			v, ok := value(o)
			if !ok {
				return "bad-value"
			}
			totalOut += v
		}
		if n > 0 && len(tx.Inputs) == 0 {
			return "missing-input"
		}
		message := txBytes(tx)
		for _, i := range tx.Inputs {
			pt := point{i.Txid, i.Index}
			if spent[pt] {
				return "double-spend"
			}
			c, ok := utxos[pt]
			if !ok {
				return "missing-input"
			}
			if c.coinbase && height-c.height < p.Maturity {
				return "immature-coinbase"
			}
			if address(i.Key) != c.to {
				return "wrong-owner"
			}
			if !signatureOK(i.Key, i.Sig, message) {
				return "bad-signature"
			}
			totalIn += c.value
			delete(utxos, pt)
			spent[pt] = true
		}
		if n > 0 {
			if totalOut > totalIn {
				return "overspend"
			}
			fees += totalIn - totalOut
		}
		id := show(txid(tx))
		for k, o := range tx.Outputs {
			v, _ := value(o)
			utxos[point{id, k}] = coin{o.To, v, height, n == 0}
		}
	}
	var coinbaseOut int64
	for _, o := range txs[0].Outputs {
		v, _ := value(o)
		coinbaseOut += v
	}
	if coinbaseOut > p.Subsidy>>(height/p.Halving)+fees {
		return "bad-coinbase"
	}
	return ""
}

type Result struct {
	Tip      *string           `json:"tip"`
	Height   int               `json:"height"`
	Rejected map[string]string `json:"rejected"`
	path     [][]Tx
}

func checkChain(c Chain, now int64) Result {
	lb, err := strconv.ParseUint(c.Params.PowLimit, 16, 32)
	if err != nil {
		panic("pow_limit")
	}
	limit := targetFromBits(uint32(lb))
	blocks, order, rejected := map[string]*branch{}, []string{}, map[string]string{}
	for position, b := range c.Blocks {
		raw, err := hex.DecodeString(b.Header)
		if err != nil || len(raw) != 80 {
			rejected[fmt.Sprintf("#%d", position)] = "bad-header"
			continue
		}
		hash := sha256d(raw)
		name := show(hash)
		if _, seen := blocks[name]; seen {
			continue
		}
		if _, seen := rejected[name]; seen {
			continue
		}
		prev, merkle := raw[4:36], raw[36:68]
		t := binary.LittleEndian.Uint32(raw[68:72])
		bits := binary.LittleEndian.Uint32(raw[72:76])
		target := targetFromBits(bits)
		if target == nil || target.Cmp(limit) > 0 {
			rejected[name] = "bad-bits"
			continue
		}
		if new(big.Int).SetBytes(reverse(hash)).Cmp(target) > 0 {
			rejected[name] = "bad-pow"
			continue
		}
		var parent *branch
		parentName := show(prev)
		if bytes.Equal(prev, make([]byte, 32)) && position == 0 {
			parent = &branch{height: -1, work: big.NewInt(0), utxos: map[point]coin{}, spent: map[point]bool{}}
		} else if _, bad := rejected[parentName]; bad {
			rejected[name] = "bad-parent"
			continue
		} else if p, ok := blocks[parentName]; ok {
			parent = p
		} else {
			rejected[name] = "unknown-parent"
			continue
		}
		times := parent.times
		if len(times) > 11 {
			times = times[len(times)-11:]
		}
		if len(times) > 0 {
			s := append([]uint32{}, times...)
			sort.Slice(s, func(i, j int) bool { return s[i] < s[j] })
			if t <= s[len(s)/2] {
				rejected[name] = "bad-time"
				continue
			}
		}
		if int64(t) > now+c.Params.MaxFuture {
			rejected[name] = "too-new"
			continue
		}
		if len(b.Txs) == 0 {
			rejected[name] = "bad-merkle"
			continue
		}
		ids := make([][]byte, len(b.Txs))
		for i, tx := range b.Txs {
			ids[i] = wtxid(tx)
		}
		if !bytes.Equal(merkleRoot(ids), merkle) {
			rejected[name] = "bad-merkle"
			continue
		}
		utxos, spent := map[point]coin{}, map[point]bool{}
		for k, v := range parent.utxos {
			utxos[k] = v
		}
		for k := range parent.spent {
			spent[k] = true
		}
		height := parent.height + 1
		if problem := applyTransactions(b.Txs, height, utxos, spent, c.Params); problem != "" {
			rejected[name] = problem
			continue
		}
		blocks[name] = &branch{height, new(big.Int).Add(parent.work, work(target)), append(append([]uint32{}, parent.times...), t),
			utxos, spent, append(append([][]Tx{}, parent.path...), b.Txs)}
		order = append(order, name)
	}
	r := Result{Height: -1, Rejected: rejected}
	for _, name := range order { // strictly more work only: of two equals, the first one seen stays
		if r.Tip == nil || blocks[name].work.Cmp(blocks[*r.Tip].work) > 0 {
			n := name
			r.Tip = &n
		}
	}
	if r.Tip != nil {
		r.Height, r.path = blocks[*r.Tip].height, blocks[*r.Tip].path
	}
	return r
}

func reverse(b []byte) []byte {
	r := make([]byte, len(b))
	for i := range b {
		r[i] = b[len(b)-1-i]
	}
	return r
}

type Deposit struct {
	Txid          string `json:"txid"`
	Index         int    `json:"index"`
	Value         int64  `json:"value"`
	Confirmations int    `json:"confirmations"`
	Decision      string `json:"decision"`
}

func deposits(c Chain, r Result, to string, needed int) []Deposit {
	depth := map[string]int{}
	for height, txs := range r.path {
		for _, tx := range txs {
			depth[show(txid(tx))] = r.Height - height + 1
		}
	}
	found := map[point]Deposit{}
	for _, b := range c.Blocks {
		for _, tx := range b.Txs {
			id := show(txid(tx))
			for k, o := range tx.Outputs {
				if o.To != to {
					continue
				}
				v, _ := strconv.ParseInt(string(o.Value), 10, 64)
				d := Deposit{id, k, v, depth[id], "not-in-best-chain"}
				if d.Confirmations >= needed {
					d.Decision = "credit"
				} else if d.Confirmations > 0 {
					d.Decision = "wait"
				}
				found[point{id, k}] = d
			}
		}
	}
	list := make([]Deposit, 0, len(found))
	for _, d := range found {
		list = append(list, d)
	}
	sort.Slice(list, func(i, j int) bool {
		if list[i].Txid != list[j].Txid {
			return list[i].Txid < list[j].Txid
		}
		return list[i].Index < list[j].Index
	})
	return list
}

var reasons = map[string]string{
	"bad-header":        "the header is not 80 bytes of hex",
	"bad-bits":          "its difficulty is easier than this network allows",
	"bad-pow":           "its hash is above its own target: nobody did the work",
	"bad-parent":        "it builds on a block that is not valid",
	"unknown-parent":    "I do not know the block that it builds on",
	"bad-time":          "its time is not later than the middle of the last 11 blocks",
	"too-new":           "its time is more than two hours ahead; it may be fine later",
	"bad-merkle":        "its transactions are not the ones that the header promises",
	"bad-coinbase":      "the miner's own transaction is missing, misplaced or pays too much",
	"bad-value":         "a transaction has an amount that is zero, negative or not a whole number",
	"double-spend":      "it spends a coin that was already spent",
	"missing-input":     "it spends a coin that never existed",
	"immature-coinbase": "it spends a miner's reward before it may be spent",
	"wrong-owner":       "it spends a coin with a key that does not own it",
	"bad-signature":     "a signature does not fit the transaction",
	"overspend":         "a transaction pays out more than it brings in",
}

func run(argv []string) int {
	asJSON, args := false, []string{}
	for _, a := range argv {
		if a == "--json" {
			asJSON = true
		} else {
			args = append(args, a)
		}
	}
	usage := func() int {
		fmt.Fprintln(os.Stderr, "Usage: chaincheck CHAIN.json ADDRESS --now UNIXTIME --confirmations N [--json]")
		return 2
	}
	flag := func(name string) (int64, bool) {
		for i, a := range args {
			if a == name && i+1 < len(args) {
				v, err := strconv.ParseInt(args[i+1], 10, 64)
				return v, err == nil
			}
		}
		return 0, false
	}
	now, ok1 := flag("--now")
	needed, ok2 := flag("--confirmations")
	if len(args) < 2 || !ok1 || !ok2 || needed < 1 {
		return usage()
	}
	path, to := args[0], args[1]
	data, err := os.ReadFile(path)
	var c Chain
	if err == nil {
		err = json.Unmarshal(data, &c)
	}
	if err == nil {
		_, err = strconv.ParseUint(c.Params.PowLimit, 16, 32)
	}
	if err != nil {
		fmt.Fprintf(os.Stderr, "I could not check %s: %v. Nothing was credited.\n", path, err)
		return 2
	}
	r := checkChain(c, now)
	found := deposits(c, r, to, int(needed))
	if asJSON {
		out, _ := json.Marshal(map[string]any{"tip": r.Tip, "height": r.Height, "rejected": r.Rejected, "deposits": found})
		fmt.Println(string(out))
		return 0
	}
	if r.Tip == nil {
		fmt.Println("There is no valid block in this file. Credit nothing.")
		return 0
	}
	fmt.Printf("Best chain: %d blocks, ending in %s.\n", r.Height+1, *r.Tip)
	names := make([]string, 0, len(r.Rejected))
	for n := range r.Rejected {
		names = append(names, n)
	}
	sort.Strings(names)
	for _, n := range names {
		short := n
		if !strings.HasPrefix(n, "#") {
			short = n[:16] + "…"
		}
		fmt.Printf("Refused block %s: %s.\n", short, reasons[r.Rejected[n]])
	}
	for _, d := range found {
		what := "do NOT credit it: it is not in the best chain"
		if d.Decision == "credit" {
			what = "credit it"
		} else if d.Decision == "wait" {
			what = fmt.Sprintf("wait for %d more blocks", int(needed)-d.Confirmations)
		}
		fmt.Printf("Deposit of %d in %s…:%d, %d confirmations: %s.\n", d.Value, d.Txid[:16], d.Index, d.Confirmations, what)
	}
	return 0
}

func main() { os.Exit(run(os.Args[1:])) }
