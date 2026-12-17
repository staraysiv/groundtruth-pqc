#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/hash.h>
#include <stdio.h>

int main(void) {
    byte digest[WC_MD5_DIGEST_SIZE];
    wc_Md5Hash((const byte *)"payload", 7, digest);
    printf("%02x\n", digest[0]);
    return 0;
}
