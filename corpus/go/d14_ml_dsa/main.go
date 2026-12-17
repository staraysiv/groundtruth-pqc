package main

import (
	"crypto/mldsa"
	"fmt"
	"os"
)

func main() {
	key, err := mldsa.GenerateKey(mldsa.MLDSA65())
	if err != nil {
		panic(err)
	}
	sig, err := key.Sign(nil, []byte(os.Args[1]), &mldsa.Options{})
	if err != nil {
		panic(err)
	}
	fmt.Println(len(sig))
}
