#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/hash.h>
#include <stdio.h>

int main(void) {
    byte digest[WC_SHA3_256_DIGEST_SIZE];
    wc_Sha3_256Hash((const byte *)"payload", 7, digest);
    printf("%02x\n", digest[0]);
    return 0;
}
