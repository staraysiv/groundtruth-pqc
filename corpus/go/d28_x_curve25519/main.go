package main

import (
	"crypto/rand"
	"fmt"
	"golang.org/x/crypto/curve25519"
)

func main() {
	scalar := make([]byte, curve25519.ScalarSize)
	rand.Read(scalar)
	pub, err := curve25519.X25519(scalar, curve25519.Basepoint)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(pub))
}
