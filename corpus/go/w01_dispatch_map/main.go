package main

import (
	"crypto/md5"
	"crypto/sha256"
	"fmt"
	"hash"
	"os"
)

var profiles = map[string]func() hash.Hash{
	"legacy": md5.New,
	"modern": sha256.New,
}

func main() {
	h := profiles[os.Args[1]]()
	h.Write([]byte(os.Args[2]))
	fmt.Printf("%x\n", h.Sum(nil))
}
