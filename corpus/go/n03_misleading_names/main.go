package main

import (
	"fmt"
	"hash/fnv"
	"os"
)

type rsaRecord struct {
	md5Column string
}

func sha256Like(s string) uint64 {
	h := fnv.New64a()
	h.Write([]byte(s))
	return h.Sum64()
}

func main() {
	r := rsaRecord{md5Column: os.Args[1]}
	fmt.Println(sha256Like(r.md5Column))
}
