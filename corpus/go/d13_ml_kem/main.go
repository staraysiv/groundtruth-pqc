package main

import (
	"crypto/mlkem"
	"fmt"
)

func main() {
	dk, err := mlkem.GenerateKey768()
	if err != nil {
		panic(err)
	}
	shared, ciphertext := dk.EncapsulationKey().Encapsulate()
	fmt.Println(len(shared), len(ciphertext))
}
