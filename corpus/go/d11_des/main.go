package main

import (
	"crypto/des"
	"fmt"
)

func main() {
	block, err := des.NewCipher(make([]byte, 8))
	if err != nil {
		panic(err)
	}
	fmt.Println(block.BlockSize())
}
