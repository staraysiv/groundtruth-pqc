package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"fmt"
	"os"
)

func main() {
	mac := hmac.New(sha256.New, []byte(os.Args[1]))
	mac.Write([]byte(os.Args[2]))
	fmt.Printf("%x\n", mac.Sum(nil))
}
