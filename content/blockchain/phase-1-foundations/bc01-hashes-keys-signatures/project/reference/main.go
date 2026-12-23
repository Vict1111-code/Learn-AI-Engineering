// certcheck signs certificates and checks them, without the internet.
package main

import (
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"regexp"
	"strings"
	"time"
	"unicode"
)

const usage = `How to use it:
  certcheck keygen KEYFILE                     make a new key, print the public half
  certcheck sign KEYFILE PDF ID NAME COURSE DATE
                                               write PDF.sig.json
  certcheck verify PDF SIGFILE REGISTRY        is this certificate genuine?`

type Certificate struct {
	ID        string `json:"id"`
	Name      string `json:"name"`
	Course    string `json:"course"`
	Issued    string `json:"issued"`
	SHA256    string `json:"sha256"`
	Key       string `json:"key"`
	Signature string `json:"signature"`
}

type Key struct {
	Key    string `json:"key"`
	From   string `json:"from"`
	Until  string `json:"until"`
	Status string `json:"status"` // active, ended or stolen
}

type Registry struct {
	Academy   string            `json:"academy"`
	Keys      []Key             `json:"keys"`
	Issued    map[string]string `json:"issued"`
	Cancelled []string          `json:"cancelled"`
}

var (
	idShape  = regexp.MustCompile(`^[A-Za-z0-9-]{1,40}$`)
	hexShape = regexp.MustCompile(`^[0-9a-f]{64}$`)
)

// record returns the exact bytes that are signed. Every field is on its own line, and no field may contain a line break.
func record(c Certificate) ([]byte, error) {
	if !idShape.MatchString(c.ID) {
		return nil, fmt.Errorf("the ID %q may contain only letters, numbers and hyphens", c.ID)
	}
	for _, text := range []string{c.Name, c.Course} {
		if text == "" || text != strings.TrimSpace(text) || strings.ContainsFunc(text, func(r rune) bool { return !unicode.IsPrint(r) }) {
			return nil, fmt.Errorf("%q must be one line of ordinary text, without spaces at the ends", text)
		}
	}
	if _, err := time.Parse("2006-01-02", c.Issued); err != nil {
		return nil, fmt.Errorf("the date %q must look like 2026-07-31", c.Issued)
	}
	if !hexShape.MatchString(c.SHA256) {
		return nil, errors.New("the fingerprint must be 64 characters from 0-9 and a-f")
	}
	return []byte(strings.Join([]string{"certificate-v1", c.ID, c.Name, c.Course, c.Issued, c.SHA256, ""}, "\n")), nil
}

func hashFile(path string) (string, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()
	h := sha256.New()
	if _, err := io.Copy(h, f); err != nil {
		return "", err
	}
	return hex.EncodeToString(h.Sum(nil)), nil
}

func keygen(path string) error {
	public, private, err := ed25519.GenerateKey(rand.Reader)
	if err != nil {
		return err
	}
	f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o600)
	if errors.Is(err, os.ErrExist) {
		return fmt.Errorf("%s already exists. A key is never overwritten", path)
	} else if err != nil {
		return err
	}
	if _, err := fmt.Fprintln(f, hex.EncodeToString(private.Seed())); err != nil {
		f.Close()
		return err
	}
	if err := f.Close(); err != nil {
		return err
	}
	fmt.Println(hex.EncodeToString(public))
	return nil
}

func sign(keyPath, pdf, id, name, course, issued string) error {
	text, err := os.ReadFile(keyPath)
	if err != nil {
		return err
	}
	seed, err := hex.DecodeString(strings.TrimSpace(string(text)))
	if err != nil || len(seed) != ed25519.SeedSize {
		return fmt.Errorf("%s is not a key file", keyPath) // never show what is in it
	}
	private := ed25519.NewKeyFromSeed(seed)
	hash, err := hashFile(pdf)
	if err != nil {
		return err
	}
	c := Certificate{ID: id, Name: name, Course: course, Issued: issued, SHA256: hash}
	message, err := record(c)
	if err != nil {
		return err
	}
	c.Key = hex.EncodeToString(private.Public().(ed25519.PublicKey))
	c.Signature = hex.EncodeToString(ed25519.Sign(private, message))
	out, err := json.MarshalIndent(c, "", "  ")
	if err != nil {
		return err
	}
	if err := os.WriteFile(pdf+".sig.json", append(out, '\n'), 0o644); err != nil {
		return err
	}
	fmt.Println("Signed. Send this file with the certificate:", pdf+".sig.json")
	return nil
}

func signatureOK(c Certificate) bool {
	key, err1 := hex.DecodeString(c.Key)
	signature, err2 := hex.DecodeString(c.Signature)
	message, err3 := record(c)
	if err1 != nil || err2 != nil || err3 != nil || len(key) != ed25519.PublicKeySize {
		return false
	}
	return ed25519.Verify(key, message, signature)
}

// decide answers with one of four words and one sentence. The order of the questions matters.
func decide(c Certificate, pdfHash string, r Registry) (string, string) {
	var key *Key
	for i := range r.Keys {
		if r.Keys[i].Key == c.Key {
			key = &r.Keys[i]
		}
	}
	if key == nil {
		return "UNKNOWN SIGNER", "This was not signed with a key of " + r.Academy + "."
	}
	if !signatureOK(c) {
		return "EDITED", "The details in the signature file were changed after signing."
	}
	if c.SHA256 != pdfHash {
		return "EDITED", "This is not the file that was signed. Ask for the original PDF."
	}
	for _, id := range r.Cancelled {
		if id == c.ID {
			return "CANCELLED", r.Academy + " has cancelled this certificate."
		}
	}
	if key.Status == "stolen" && r.Issued[c.ID] != c.SHA256 {
		return "UNKNOWN SIGNER", "This key was stolen, and the certificate is not on the public list of " + r.Academy + "."
	}
	if c.Issued < key.From || (key.Until != "" && c.Issued > key.Until) {
		return "UNKNOWN SIGNER", "The key was not in use on " + c.Issued + "."
	}
	return "GENUINE", r.Academy + " gave this to " + c.Name + " for " + c.Course + ", dated " + c.Issued + ". It was not changed."
}

func readJSON(path string, into any) error {
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	if err := json.Unmarshal(data, into); err != nil {
		return fmt.Errorf("%s is not a file that I can read", path)
	}
	return nil
}

func verify(pdf, sigPath, registryPath string) (bool, error) {
	var c Certificate
	var r Registry
	if err := readJSON(sigPath, &c); err != nil {
		return false, err
	}
	if err := readJSON(registryPath, &r); err != nil {
		return false, err
	}
	hash, err := hashFile(pdf)
	if err != nil {
		return false, err
	}
	word, why := decide(c, hash, r)
	fmt.Println(word)
	fmt.Println(why)
	return word == "GENUINE", nil
}

func main() {
	a := os.Args[1:]
	genuine, err := true, errors.New(usage)
	switch {
	case len(a) == 2 && a[0] == "keygen":
		err = keygen(a[1])
	case len(a) == 7 && a[0] == "sign":
		err = sign(a[1], a[2], a[3], a[4], a[5], a[6])
	case len(a) == 4 && a[0] == "verify":
		genuine, err = verify(a[1], a[2], a[3])
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(2)
	}
	if !genuine {
		os.Exit(1)
	}
}
