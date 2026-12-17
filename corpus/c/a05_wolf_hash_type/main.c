#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/hash.h>
#include <stdio.h>

#define FINGERPRINT_HASH WC_HASH_TYPE_SHA

int main(void) {
    byte digest[WC_MAX_DIGEST_SIZE];
    wc_Hash(FINGERPRINT_HASH, (const byte *)"payload", 7, digest, sizeof digest);
    printf("%02x\n", digest[0]);
    return 0;
}
