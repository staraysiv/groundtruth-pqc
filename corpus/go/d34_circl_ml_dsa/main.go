package main

import (
	"crypto/rand"
	"fmt"

	"github.com/cloudflare/circl/sign/mldsa/mldsa65"
)

func main() {
	pk, sk, err := mldsa65.GenerateKey(rand.Reader)
	if err != nil {
		panic(err)
	}
	sig := make([]byte, mldsa65.SignatureSize)
	if err := mldsa65.SignTo(sk, []byte("release manifest"), nil, true, sig); err != nil {
		panic(err)
	}
	fmt.Println(mldsa65.Verify(pk, []byte("release manifest"), nil, sig))
}
