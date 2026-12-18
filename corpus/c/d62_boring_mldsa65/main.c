#include <stdint.h>
#include <stdio.h>
#include <openssl/mldsa.h>

int main(void) {
    static uint8_t pub_bytes[MLDSA65_PUBLIC_KEY_BYTES], seed[MLDSA_SEED_BYTES], sig[MLDSA65_SIGNATURE_BYTES];
    static struct MLDSA65_private_key priv;
    if (!MLDSA65_generate_key(pub_bytes, seed, &priv)) return 1;
    if (!MLDSA65_sign(sig, &priv, (const uint8_t *)"release", 7, NULL, 0)) return 1;
    printf("%zu\n", sizeof sig);
    return 0;
}
