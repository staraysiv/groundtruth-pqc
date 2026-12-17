#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char key[crypto_aead_xchacha20poly1305_ietf_KEYBYTES];
    unsigned char nonce[crypto_aead_xchacha20poly1305_ietf_NPUBBYTES];
    unsigned char out[64];
    unsigned long long out_len;
    if (sodium_init() < 0) return 1;
    crypto_aead_xchacha20poly1305_ietf_keygen(key);
    randombytes_buf(nonce, sizeof nonce);
    crypto_aead_xchacha20poly1305_ietf_encrypt(out, &out_len, (const unsigned char *)"ledger", 6, NULL, 0, NULL, nonce, key);
    printf("%llu\n", out_len);
    return 0;
}
