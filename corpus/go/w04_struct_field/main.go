package main

import (
	"crypto/cipher"
	"crypto/des"
	"fmt"
)

type sealer struct {
	newBlock func(key []byte) (cipher.Block, error)
}

func main() {
	s := sealer{newBlock: des.NewCipher}
	block, err := s.newBlock(make([]byte, 8))
	if err != nil {
		panic(err)
	}
	fmt.Println(block.BlockSize())
}
