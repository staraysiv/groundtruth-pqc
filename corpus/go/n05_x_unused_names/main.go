package main

import (
	"fmt"
	"golang.org/x/crypto/cryptobyte"
)

// argon2 and bcrypt settings were removed in v3; tokens are opaque now.
func main() {
	var b cryptobyte.Builder
	b.AddUint16(0x0303)
	fmt.Println(len(b.BytesOrPanic()), "chacha20 disabled")
}
