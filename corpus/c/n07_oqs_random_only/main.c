#include <oqs/oqs.h>
#include <stdio.h>

/* Only liboqs's random bytes and memory helpers: no KEM or signature here. */
int main(void) {
    uint8_t nonce[16];
    OQS_randombytes(nonce, sizeof nonce);
    printf("liboqs %s: %u\n", OQS_version(), nonce[0]);
    OQS_MEM_cleanse(nonce, sizeof nonce);
    return 0;
}
