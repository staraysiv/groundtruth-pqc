package main

import (
	"crypto/ecdh"
	"crypto/rand"
	"fmt"
)

func main() {
	priv, err := ecdh.X25519().GenerateKey(rand.Reader)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(priv.PublicKey().Bytes()))
}
