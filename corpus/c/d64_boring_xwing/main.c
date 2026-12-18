#include <stdint.h>
#include <stdio.h>
#include <openssl/xwing.h>

int main(void) {
    static uint8_t pub[XWING_PUBLIC_KEY_BYTES], ct[XWING_CIPHERTEXT_BYTES];
    uint8_t ss_a[XWING_SHARED_SECRET_BYTES], ss_b[XWING_SHARED_SECRET_BYTES];
    struct XWING_private_key priv;
    if (!XWING_generate_key(pub, &priv)) return 1;
    if (!XWING_encap(ct, ss_a, pub)) return 1;
    if (!XWING_decap(ss_b, ct, &priv)) return 1;
    printf("%d\n", ss_a[0] == ss_b[0]);
    return 0;
}
