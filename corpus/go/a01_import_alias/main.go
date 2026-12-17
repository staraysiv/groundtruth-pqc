package main

import (
	fp "crypto/sha1"
	"fmt"
	"os"
)

func main() {
	fmt.Printf("%x\n", fp.Sum([]byte(os.Args[1])))
}
