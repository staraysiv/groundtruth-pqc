package main

import (
	"fmt"

	"github.com/tink-crypto/tink-go/v2/aead"
	"github.com/tink-crypto/tink-go/v2/keyset"
)

func main() {
	h, err := keyset.NewHandle(aead.AES256GCMKeyTemplate())
	if err != nil {
		panic(err)
	}
	a, err := aead.New(h)
	if err != nil {
		panic(err)
	}
	ct, _ := a.Encrypt([]byte("customer record"), []byte("tenant-7"))
	fmt.Println(len(ct))
}
