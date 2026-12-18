package main

import (
	"crypto/subtle"
	"encoding/hex"
	"fmt"
	"os"
)

// Comparing tokens in constant time is not choosing an algorithm.
func main() {
	want, _ := hex.DecodeString("73657373696f6e")
	fmt.Println(subtle.ConstantTimeCompare(want, []byte(os.Args[1])) == 1)
}
