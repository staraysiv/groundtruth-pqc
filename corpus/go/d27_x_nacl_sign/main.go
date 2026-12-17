package main

import (
	"crypto/rand"
	"fmt"
	"golang.org/x/crypto/nacl/sign"
)

func main() {
	_, priv, err := sign.GenerateKey(rand.Reader)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(sign.Sign(nil, []byte("release manifest"), priv)))
}
