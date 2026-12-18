#include "kem.h"
#include <openssl/mlkem.h>

int session_key(uint8_t out[32]) {
    static uint8_t pub_bytes[MLKEM1024_PUBLIC_KEY_BYTES], ct[MLKEM1024_CIPHERTEXT_BYTES];
    static struct MLKEM1024_private_key priv;
    static struct MLKEM1024_public_key pub;
    MLKEM1024_generate_key(pub_bytes, NULL, &priv);
    MLKEM1024_public_from_private(&pub, &priv);
    MLKEM1024_encap(ct, out, &pub);
    return 1;
}
