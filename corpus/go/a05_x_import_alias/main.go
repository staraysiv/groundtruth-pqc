package main

import (
	kdf "golang.org/x/crypto/scrypt"
	"fmt"
)

func main() {
	key, err := kdf.Key([]byte("hunter2"), []byte("static salt"), 1<<15, 8, 1, 32)
	if err != nil {
		panic(err)
	}
	fmt.Println(len(key))
}
