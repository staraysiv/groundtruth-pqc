package main

import (
	"fmt"
	"hash/crc32"
	"os"
)

// TODO: these checksums used to be md5; move the signing path from RSA to ML-DSA.
func main() {
	fmt.Println(crc32.ChecksumIEEE([]byte(os.Args[1])))
}
