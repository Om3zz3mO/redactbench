//go:build ignore

// Command redactcli_extra runs ExtraRedact (NetBird + RedactBench rules)
// over JSONL read from stdin.
package main

import (
	"encoding/json"
	"errors"
	"io"
	"log"
	"os"
	"time"

	"github.com/netbirdio/netbird/proxy/internal/middleware/builtin/llm_guardrail"
)

type record struct {
	ID       string  `json:"id"`
	Text     string  `json:"text"`
	Redacted string  `json:"redacted"`
	Micros   float64 `json:"micros"`
}

func main() {
	in := json.NewDecoder(os.Stdin)
	out := json.NewEncoder(os.Stdout)
	out.SetEscapeHTML(false)

	for {
		var r record
		if err := in.Decode(&r); errors.Is(err, io.EOF) {
			return
		} else if err != nil {
			log.Fatalf("bad input: %v", err)
		}
		start := time.Now()
		r.Redacted = llm_guardrail.ExtraRedact(r.Text)
		r.Micros = float64(time.Since(start).Nanoseconds()) / 1000
		if err := out.Encode(r); err != nil {
			log.Fatalf("write: %v", err)
		}
	}
}
