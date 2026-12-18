package main

import (
	"fmt"
	"os"

	"github.com/cloudflare/circl/kem/schemes"
)

func main() {
	name := os.Getenv("KEM_SCHEME")
	if name == "" {
		name = "ML-KEM-768"
	}
	scheme := schemes.ByName(name)
	if scheme == nil {
		panic("unknown KEM " + name)
	}
	pk, _, err := scheme.GenerateKeyPair()
	if err != nil {
		panic(err)
	}
	ct, _, _ := scheme.Encapsulate(pk)
	fmt.Println(len(ct))
}
