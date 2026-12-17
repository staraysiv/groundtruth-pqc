package main

import (
	"crypto/rand"
	"fmt"
	"golang.org/x/crypto/nacl/box"
)

func main() {
	pub, priv, err := box.GenerateKey(rand.Reader)
	if err != nil {
		panic(err)
	}
	var nonce [24]byte
	sealed := box.Seal(nil, []byte("ledger entry"), &nonce, pub, priv)
	fmt.Println(len(sealed))
}
