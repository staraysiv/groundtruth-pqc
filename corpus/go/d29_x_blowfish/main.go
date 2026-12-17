package main

import (
	"fmt"
	"golang.org/x/crypto/blowfish"
)

func main() {
	c, err := blowfish.NewCipher([]byte("sixteen byte key"))
	if err != nil {
		panic(err)
	}
	fmt.Println(c.BlockSize())
}
