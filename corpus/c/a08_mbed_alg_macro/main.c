#include <psa/crypto.h>
#include <stdio.h>

#define FINGERPRINT_ALG PSA_ALG_SHA_1

int main(void) {
    uint8_t digest[20];
    size_t len;
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_hash_compute(FINGERPRINT_ALG, (const uint8_t *)"cert", 4, digest, sizeof digest, &len);
    printf("%u\n", digest[0]);
    return 0;
}
