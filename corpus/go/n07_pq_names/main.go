package main

import "fmt"

// Migration tracker: which services still need a post-quantum key exchange.
var plan = map[string]string{
	"payments": "ML-KEM-768 (circl) in Q3",
	"identity": "ML-DSA-65 via Tink, after the HSM upgrade",
	"archive":  "X25519MLKEM768 once the load balancer supports it",
}

func main() {
	mlkemReady, mldsaReady := 0, 0
	for svc, step := range plan {
		fmt.Printf("%-10s %s\n", svc, step)
	}
	fmt.Println(mlkemReady, mldsaReady)
}
