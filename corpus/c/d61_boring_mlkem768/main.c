#include <stdint.h>
#include <stdio.h>
#include <openssl/mlkem.h>

int main(void) {
    static uint8_t pub_bytes[MLKEM768_PUBLIC_KEY_BYTES], ct[MLKEM768_CIPHERTEXT_BYTES];
    uint8_t ss_a[MLKEM_SHARED_SECRET_BYTES], ss_b[MLKEM_SHARED_SECRET_BYTES];
    static struct MLKEM768_private_key priv;
    static struct MLKEM768_public_key pub;
    MLKEM768_generate_key(pub_bytes, NULL, &priv);
    MLKEM768_public_from_private(&pub, &priv);
    MLKEM768_encap(ct, ss_a, &pub);
    if (!MLKEM768_decap(ss_b, ct, sizeof ct, &priv)) return 1;
    printf("%d\n", ss_a[0] == ss_b[0]);
    return 0;
}
