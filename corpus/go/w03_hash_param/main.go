package main

import (
	"crypto"
	_ "crypto/sha1"
	"fmt"
	"os"
)

func fingerprint(h crypto.Hash, data []byte) []byte {
	d := h.New()
	d.Write(data)
	return d.Sum(nil)
}

func main() {
	fmt.Printf("%x\n", fingerprint(crypto.SHA1, []byte(os.Args[1])))
}
