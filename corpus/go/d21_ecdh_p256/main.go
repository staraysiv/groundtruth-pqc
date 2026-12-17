package main

import (
	"crypto/ecdh"
	"crypto/rand"
	"fmt"
)

func main() {
	priv, err := ecdh.P256().GenerateKey(rand.Reader)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(priv.PublicKey().Bytes()))
}
