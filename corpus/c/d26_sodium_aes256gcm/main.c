#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char key[crypto_aead_aes256gcm_KEYBYTES];
    unsigned char nonce[crypto_aead_aes256gcm_NPUBBYTES] = {0};
    unsigned char out[64];
    unsigned long long out_len;
    if (sodium_init() < 0 || !crypto_aead_aes256gcm_is_available()) return 1;
    crypto_aead_aes256gcm_keygen(key);
    crypto_aead_aes256gcm_encrypt(out, &out_len, (const unsigned char *)"ledger", 6, NULL, 0, NULL, nonce, key);
    printf("%llu\n", out_len);
    return 0;
}
