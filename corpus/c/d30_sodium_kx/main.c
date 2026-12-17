#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char pk[crypto_kx_PUBLICKEYBYTES], sk[crypto_kx_SECRETKEYBYTES];
    if (sodium_init() < 0) return 1;
    crypto_kx_keypair(pk, sk);
    printf("%u\n", pk[0]);
    return 0;
}
