package main

import (
	"crypto/ed25519"
	"encoding/hex"
	"os"
	"path/filepath"
	"testing"
)

var (
	seed    = make([]byte, 32)
	private = ed25519.NewKeyFromSeed(seed)
	public  = hex.EncodeToString(private.Public().(ed25519.PublicKey))
	hash    = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
)

func certificate(t *testing.T, id, issued string) Certificate {
	t.Helper()
	c := Certificate{ID: id, Name: "Ada Obi", Course: "Web development", Issued: issued, SHA256: hash, Key: public}
	m, err := record(c)
	if err != nil {
		t.Fatal(err)
	}
	c.Signature = hex.EncodeToString(ed25519.Sign(private, m))
	return c
}

func TestDecide(t *testing.T) {
	good := certificate(t, "A-1", "2026-03-01")
	active := Registry{Academy: "X", Keys: []Key{{public, "2026-01-01", "", "active"}}}
	ended := Registry{Academy: "X", Keys: []Key{{public, "2026-01-01", "2026-03-01", "ended"}}}
	stolen := Registry{Academy: "X", Keys: []Key{{public, "2026-01-01", "2026-06-01", "stolen"}}, Issued: map[string]string{"A-1": hash}}
	cancelled := active
	cancelled.Cancelled = []string{"A-1"}
	changed := good
	changed.Issued = "2026-03-02"
	for _, c := range []struct {
		name string
		cert Certificate
		hash string
		reg  Registry
		want string
	}{
		{"genuine", good, hash, active, "GENUINE"},
		{"other file", good, "00" + hash[2:], active, "EDITED"},
		{"date changed", changed, hash, active, "EDITED"},
		{"unknown key", good, hash, Registry{Academy: "X"}, "UNKNOWN SIGNER"},
		{"cancelled", good, hash, cancelled, "CANCELLED"},
		{"last day of the key", good, hash, ended, "GENUINE"},
		{"after the last day", certificate(t, "A-2", "2026-03-02"), hash, ended, "UNKNOWN SIGNER"},
		{"stolen key, on the list", good, hash, stolen, "GENUINE"},
		{"stolen key, not on the list", certificate(t, "A-9", "2026-02-01"), hash, stolen, "UNKNOWN SIGNER"},
	} {
		if got, _ := decide(c.cert, c.hash, c.reg); got != c.want {
			t.Errorf("%s: got %s, want %s", c.name, got, c.want)
		}
	}
}

func TestRecordRefusesTricks(t *testing.T) {
	for _, c := range [][4]string{{"A\n2026", "Ada", "2026-01-01", hash}, {"", "Ada", "2026-01-01", hash}, {"A", "Ada", "1 May", hash}, {"A", "Ada", "2026-02-30", hash}, {"A", "Ada", "2026-01-01", "abc"}, {"A", "Ada\nObi", "2026-01-01", hash}, {"A", " Ada", "2026-01-01", hash}} {
		if _, err := record(Certificate{ID: c[0], Name: c[1], Course: "Go", Issued: c[2], SHA256: c[3]}); err == nil {
			t.Errorf("accepted %q", c)
		}
	}
}

func TestKeyIsNeverOverwrittenAndOnlyForTheOwner(t *testing.T) {
	p := filepath.Join(t.TempDir(), "k")
	if err := keygen(p); err != nil {
		t.Fatal(err)
	}
	before, _ := os.ReadFile(p)
	if keygen(p) == nil {
		t.Error("a second keygen must refuse")
	}
	after, _ := os.ReadFile(p)
	if string(before) != string(after) {
		t.Error("the key was changed")
	}
	if info, _ := os.Stat(p); os.PathSeparator == '/' && info.Mode().Perm() != 0o600 {
		t.Errorf("mode %v", info.Mode())
	}
}

func TestOneChangedCharacterIsAlwaysNoticed(t *testing.T) {
	good := certificate(t, "A-1", "2026-03-01")
	flip := func(s string) string {
		last := byte('0')
		if s[len(s)-1] == '0' {
			last = '1'
		}
		return s[:len(s)-1] + string(last)
	}
	for name, change := range map[string]func(*Certificate){
		"id": func(c *Certificate) { c.ID = "A-2" }, "name": func(c *Certificate) { c.Name = "Ada Obj" },
		"course": func(c *Certificate) { c.Course = "Web Development" }, "date": func(c *Certificate) { c.Issued = "2026-03-02" },
		"hash": func(c *Certificate) { c.SHA256 = flip(c.SHA256) }, "signature": func(c *Certificate) { c.Signature = flip(c.Signature) },
		"key": func(c *Certificate) { c.Key = flip(c.Key) },
	} {
		c := good
		change(&c)
		if signatureOK(c) {
			t.Errorf("%s was changed and nobody noticed", name)
		}
	}
}
