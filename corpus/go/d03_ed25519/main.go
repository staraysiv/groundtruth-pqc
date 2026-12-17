package main

import (
	"crypto/ed25519"
	"fmt"
	"os"
)

func main() {
	_, priv, err := ed25519.GenerateKey(nil)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(ed25519.Sign(priv, []byte(os.Args[1]))))
}
