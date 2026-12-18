package main

import (
	"crypto/rand"
	"fmt"

	"github.com/cloudflare/circl/sign/ed448"
)

func main() {
	pub, priv, err := ed448.GenerateKey(rand.Reader)
	if err != nil {
		panic(err)
	}
	sig := ed448.Sign(priv, []byte("audit record"), "")
	fmt.Println(ed448.Verify(pub, []byte("audit record"), sig, ""))
}
