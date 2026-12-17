package main

import (
	"crypto/rand"
	"fmt"
	"golang.org/x/crypto/argon2"
)

func main() {
	salt := make([]byte, 16)
	rand.Read(salt)
	key := argon2.IDKey([]byte("hunter2"), salt, 1, 64*1024, 4, 32)
	fmt.Println(len(key))
}
