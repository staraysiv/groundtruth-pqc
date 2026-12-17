package main

import (
	"crypto/hkdf"
	"crypto/sha256"
	"fmt"
	"os"
)

func main() {
	key, err := hkdf.Key(sha256.New, []byte(os.Args[1]), nil, "session", 32)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(key))
}
