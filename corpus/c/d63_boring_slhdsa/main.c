#include <stdint.h>
#include <stdio.h>
#include <openssl/slhdsa.h>

int main(void) {
    uint8_t pub[SLHDSA_SHA2_128S_PUBLIC_KEY_BYTES], priv[SLHDSA_SHA2_128S_PRIVATE_KEY_BYTES];
    static uint8_t sig[SLHDSA_SHA2_128S_SIGNATURE_BYTES];
    SLHDSA_SHA2_128S_generate_key(pub, priv);
    if (!SLHDSA_SHA2_128S_sign(sig, priv, (const uint8_t *)"firmware", 8, NULL, 0)) return 1;
    printf("%d\n", SLHDSA_SHA2_128S_verify(sig, sizeof sig, pub, (const uint8_t *)"firmware", 8, NULL, 0));
    return 0;
}
