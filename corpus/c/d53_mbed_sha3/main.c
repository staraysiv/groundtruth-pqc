#include <psa/crypto.h>
#include <stdio.h>

int main(void) {
    uint8_t digest[32];
    size_t len;
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_hash_compute(PSA_ALG_SHA3_256, (const uint8_t *)"payload", 7, digest, sizeof digest, &len);
    printf("%u\n", digest[0]);
    return 0;
}
