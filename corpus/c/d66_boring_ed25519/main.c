#include <stdint.h>
#include <stdio.h>
#include <openssl/curve25519.h>

int main(void) {
    uint8_t pub[32], priv[ED25519_PRIVATE_KEY_LEN], sig[ED25519_SIGNATURE_LEN];
    ED25519_keypair(pub, priv);
    if (!ED25519_sign(sig, (const uint8_t *)"release", 7, priv)) return 1;
    printf("%d\n", ED25519_verify((const uint8_t *)"release", 7, sig, pub));
    return 0;
}
