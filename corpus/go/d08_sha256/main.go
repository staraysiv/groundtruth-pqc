package main

import (
	"crypto/sha256"
	"fmt"
	"os"
)

func main() {
	fmt.Printf("%x\n", sha256.Sum256([]byte(os.Args[1])))
}
