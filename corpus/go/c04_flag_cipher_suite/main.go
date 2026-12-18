package main

import (
	"crypto/tls"
	"flag"
	"fmt"
)

func main() {
	name := flag.String("suite", "TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256", "TLS 1.2 cipher suite")
	flag.Parse()
	cfg := &tls.Config{MaxVersion: tls.VersionTLS12}
	for _, s := range tls.CipherSuites() {
		if s.Name == *name {
			cfg.CipherSuites = []uint16{s.ID}
		}
	}
	fmt.Println(len(cfg.CipherSuites))
}
