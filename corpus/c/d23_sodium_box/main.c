#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char pk[crypto_box_PUBLICKEYBYTES], sk[crypto_box_SECRETKEYBYTES];
    if (sodium_init() < 0) return 1;
    crypto_box_keypair(pk, sk);
    printf("%u\n", pk[0]);
    return 0;
}
