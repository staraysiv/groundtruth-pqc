package main

import (
	"crypto/rc4"
	"fmt"
	"os"
)

func main() {
	c, err := rc4.NewCipher([]byte(os.Args[1]))
	if err != nil {
		panic(err)
	}
	out := make([]byte, len(os.Args[2]))
	c.XORKeyStream(out, []byte(os.Args[2]))
	fmt.Printf("%x\n", out)
}
