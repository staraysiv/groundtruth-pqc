package main

import (
	"fmt"

	"github.com/tink-crypto/tink-go/v2/keyset"
	"github.com/tink-crypto/tink-go/v2/signature"
	"github.com/tink-crypto/tink-go/v2/signature/mldsa"
)

func main() {
	params, err := mldsa.NewParameters(mldsa.MLDSA65, mldsa.VariantTink)
	if err != nil {
		panic(err)
	}
	m := keyset.NewManager()
	id, err := m.AddNewKeyFromParameters(params)
	if err != nil {
		panic(err)
	}
	m.SetPrimary(id)
	h, _ := m.Handle()
	signer, err := signature.NewSigner(h)
	if err != nil {
		panic(err)
	}
	sig, _ := signer.Sign([]byte("firmware image"))
	fmt.Println(len(sig))
}
