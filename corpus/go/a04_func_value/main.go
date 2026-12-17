package main

import (
	"crypto/md5"
	"fmt"
	"os"
)

var newChecksum = md5.New

func main() {
	h := newChecksum()
	h.Write([]byte(os.Args[1]))
	fmt.Printf("%x\n", h.Sum(nil))
}
