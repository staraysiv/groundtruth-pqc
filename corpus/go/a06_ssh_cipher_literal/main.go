package main

import (
	"fmt"
	"golang.org/x/crypto/ssh"
)

const legacyCipher = "aes128-ctr"

func main() {
	config := &ssh.ServerConfig{Config: ssh.Config{Ciphers: []string{legacyCipher}}}
	fmt.Println(config.Ciphers)
}
