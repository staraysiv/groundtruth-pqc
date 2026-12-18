package main

import "crypto/mlkem"

// newSessionKey is the one place the service picks its key encapsulation.
func newSessionKey() (*mlkem.DecapsulationKey1024, error) {
	return mlkem.GenerateKey1024()
}
