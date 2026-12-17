package main

import (
	"crypto/hpke"
	"fmt"
	"os"
	"strconv"
)

func main() {
	v := os.Getenv("HPKE_KEM")
	if v == "" {
		v = "0x0041"
	}
	id, err := strconv.ParseUint(v, 0, 16)
	if err != nil {
		panic(err)
	}
	kem, err := hpke.NewKEM(uint16(id))
	if err != nil {
		panic(err)
	}
	fmt.Println(kem.ID())
}
