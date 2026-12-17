#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/hmac.h>
#include <stdio.h>

int main(void) {
    Hmac hmac;
    byte key[32] = {0}, tag[WC_SHA256_DIGEST_SIZE];
    wc_HmacInit(&hmac, NULL, INVALID_DEVID);
    wc_HmacSetKey(&hmac, WC_SHA256, key, sizeof key);
    wc_HmacUpdate(&hmac, (const byte *)"payload", 7);
    wc_HmacFinal(&hmac, tag);
    printf("%02x\n", tag[0]);
    return 0;
}
