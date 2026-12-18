package main

import "fmt"

func main() {
	dk, err := newSessionKey()
	if err != nil {
		panic(err)
	}
	shared, ct := dk.EncapsulationKey().Encapsulate()
	fmt.Println(len(shared), len(ct))
}
