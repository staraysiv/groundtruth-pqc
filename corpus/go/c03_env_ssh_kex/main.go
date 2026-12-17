package main

import (
	"fmt"
	"os"
	"golang.org/x/crypto/ssh"
)

func main() {
	kex := os.Getenv("SSH_KEX")
	if kex == "" {
		kex = "diffie-hellman-group14-sha1"
	}
	config := ssh.Config{KeyExchanges: []string{kex}}
	fmt.Println(config.KeyExchanges)
}
