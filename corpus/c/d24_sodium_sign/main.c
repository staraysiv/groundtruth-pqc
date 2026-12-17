#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char pk[crypto_sign_PUBLICKEYBYTES], sk[crypto_sign_SECRETKEYBYTES];
    if (sodium_init() < 0) return 1;
    crypto_sign_keypair(pk, sk);
    printf("%u\n", pk[0]);
    return 0;
}
