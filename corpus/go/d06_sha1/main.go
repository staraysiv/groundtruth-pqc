package main

import (
	"crypto/sha1"
	"fmt"
	"os"
)

func main() {
	h := sha1.New()
	h.Write([]byte(os.Args[1]))
	fmt.Printf("%x\n", h.Sum(nil))
}
