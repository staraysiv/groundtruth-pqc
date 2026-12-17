package main

import (
	"crypto/des"
	"fmt"
)

func main() {
	block, err := des.NewTripleDESCipher(make([]byte, 24))
	if err != nil {
		panic(err)
	}
	fmt.Println(block.BlockSize())
}
