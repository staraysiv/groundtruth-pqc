package main

import (
	"fmt"
)

func main() {
	key, err := newSigningKey()
	if err != nil {
		panic(err)
	}
	fmt.Println(key.Curve.Params().Name)
}
