package main

import (
	"fmt"

	"github.com/cloudflare/circl/kem/hybrid"
)

func main() {
	scheme := hybrid.X25519MLKEM768()
	pk, sk, err := scheme.GenerateKeyPair()
	if err != nil {
		panic(err)
	}
	ct, ss, err := scheme.Encapsulate(pk)
	if err != nil {
		panic(err)
	}
	ss2, _ := scheme.Decapsulate(sk, ct)
	fmt.Println(len(ss), len(ss2))
}
