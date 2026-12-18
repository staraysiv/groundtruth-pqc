package main

import (
	"fmt"

	"github.com/tink-crypto/tink-go/v2/hybrid"
	"github.com/tink-crypto/tink-go/v2/keyset"
)

func main() {
	priv, err := keyset.NewHandle(hybrid.DHKEM_X25519_HKDF_SHA256_HKDF_SHA256_AES_256_GCM_Key_Template())
	if err != nil {
		panic(err)
	}
	pub, _ := priv.Public()
	enc, err := hybrid.NewHybridEncrypt(pub)
	if err != nil {
		panic(err)
	}
	ct, _ := enc.Encrypt([]byte("backup key"), nil)
	fmt.Println(len(ct))
}
