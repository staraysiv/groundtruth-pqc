package main

import (
	"crypto/pbkdf2"
	"crypto/rand"
	"crypto/sha256"
	"fmt"
	"os"
)

func main() {
	salt := make([]byte, 16)
	rand.Read(salt)
	key, err := pbkdf2.Key(sha256.New, os.Args[1], salt, 600000, 32)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(key))
}
