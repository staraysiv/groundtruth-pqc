#include <mbedtls/base64.h>
#include <stdio.h>

/* Base64 for a token is encoding, not cryptography. */
int main(void) {
    unsigned char out[64];
    size_t out_len;
    mbedtls_base64_encode(out, sizeof out, &out_len, (const unsigned char *)"session-token", 13);
    printf("%.*s\n", (int)out_len, out);
    return 0;
}
