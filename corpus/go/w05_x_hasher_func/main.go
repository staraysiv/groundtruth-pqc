package main

import (
	"fmt"
	"hash"
	"golang.org/x/crypto/md4"
	"golang.org/x/crypto/blake2b"
)

func digest(newHash func() hash.Hash, data []byte) []byte {
	h := newHash()
	h.Write(data)
	return h.Sum(nil)
}

func main() {
	fmt.Printf("%x\n", digest(md4.New, []byte("payload")))
	b, _ := blake2b.New256(nil)
	fmt.Println(b.Size())
}
