package main

import (
	"crypto"
	_ "crypto/sha1"
	"fmt"
	"os"
)

func main() {
	h := crypto.SHA1.New()
	h.Write([]byte(os.Args[1]))
	fmt.Printf("%x\n", h.Sum(nil))
}
