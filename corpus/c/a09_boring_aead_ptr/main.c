#include <stdint.h>
#include <stdio.h>
#include <openssl/aead.h>
#include <openssl/rand.h>

static const EVP_AEAD *(*const record_aead)(void) = EVP_aead_aes_128_gcm_siv;

int main(void) {
    uint8_t key[16], nonce[12], out[64];
    size_t out_len;
    EVP_AEAD_CTX ctx;
    RAND_bytes(key, sizeof key);
    RAND_bytes(nonce, sizeof nonce);
    if (!EVP_AEAD_CTX_init(&ctx, record_aead(), key, sizeof key, EVP_AEAD_DEFAULT_TAG_LENGTH, NULL)) return 1;
    EVP_AEAD_CTX_seal(&ctx, out, &out_len, sizeof out, nonce, sizeof nonce, (const uint8_t *)"ledger", 6, NULL, 0);
    EVP_AEAD_CTX_cleanup(&ctx);
    printf("%zu\n", out_len);
    return 0;
}
