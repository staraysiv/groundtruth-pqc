#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <openssl/base64.h>
#include <openssl/mem.h>

/* Base64 and a constant-time compare are not algorithms to inventory. */
int main(void) {
    uint8_t out[64];
    size_t n = EVP_EncodeBlock(out, (const uint8_t *)"session-token", 13);
    printf("%.*s %d\n", (int)n, out, CRYPTO_memcmp(out, out, n));
    OPENSSL_cleanse(out, sizeof out);
    return 0;
}
