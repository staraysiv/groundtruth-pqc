package main

import (
	"crypto/rand"
	"fmt"

	pq "github.com/cloudflare/circl/sign/mldsa/mldsa87"
)

func main() {
	pk, sk, err := pq.GenerateKey(rand.Reader)
	if err != nil {
		panic(err)
	}
	sig := make([]byte, pq.SignatureSize)
	_ = pq.SignTo(sk, []byte("token"), nil, false, sig)
	fmt.Println(pq.Verify(pk, []byte("token"), nil, sig))
}
