package main

import (
	"crypto/hpke"
	"encoding/json"
	"fmt"
	"os"
)

type config struct {
	AEAD uint16 `json:"aead_id"`
}

func main() {
	raw, err := os.ReadFile("config.json")
	if err != nil {
		panic(err)
	}
	var cfg config
	if err := json.Unmarshal(raw, &cfg); err != nil {
		panic(err)
	}
	aead, err := hpke.NewAEAD(cfg.AEAD)
	if err != nil {
		panic(err)
	}
	fmt.Println(aead.ID())
}
