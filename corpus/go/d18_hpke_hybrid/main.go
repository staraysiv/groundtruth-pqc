package main

import (
	"crypto/hpke"
	"fmt"
	"os"
)

func main() {
	kem := hpke.MLKEM768X25519()
	priv, err := kem.GenerateKey()
	if err != nil {
		panic(err)
	}
	ct, err := hpke.Seal(priv.PublicKey(), hpke.HKDFSHA256(), hpke.AES256GCM(), nil, []byte(os.Args[1]))
	if err != nil {
		panic(err)
	}
	fmt.Println(len(ct))
}
