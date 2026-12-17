package main

import (
	"crypto/dsa"
	"crypto/rand"
	"fmt"
)

func main() {
	var params dsa.Parameters
	if err := dsa.GenerateParameters(&params, rand.Reader, dsa.L2048N256); err != nil {
		panic(err)
	}
	fmt.Println(params.P.BitLen())
}
