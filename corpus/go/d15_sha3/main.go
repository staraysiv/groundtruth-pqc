package main

import (
	"crypto/sha3"
	"fmt"
	"os"
)

func main() {
	fmt.Printf("%x\n", sha3.Sum256([]byte(os.Args[1])))
}
