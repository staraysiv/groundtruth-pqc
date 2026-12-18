package main

import (
	"crypto/rand"
	"fmt"

	"github.com/cloudflare/circl/kem/mlkem/mlkem768"
)

func main() {
	pk, sk, err := mlkem768.GenerateKeyPair(rand.Reader)
	if err != nil {
		panic(err)
	}
	ct := make([]byte, mlkem768.CiphertextSize)
	ss := make([]byte, mlkem768.SharedKeySize)
	pk.EncapsulateTo(ct, ss, nil)
	sk.DecapsulateTo(ss, ct)
	fmt.Println(len(ct))
}
