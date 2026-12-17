package main

import (
	. "crypto/md5"
	"fmt"
	"os"
)

func main() {
	fmt.Printf("%x\n", Sum([]byte(os.Args[1])))
}
