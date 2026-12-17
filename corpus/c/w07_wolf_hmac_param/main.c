#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/hmac.h>
#include <stdio.h>

static int mac(int type, const byte *key, word32 key_len, byte *tag) {
    Hmac hmac;
    wc_HmacInit(&hmac, NULL, INVALID_DEVID);
    wc_HmacSetKey(&hmac, type, key, key_len);
    wc_HmacUpdate(&hmac, (const byte *)"payload", 7);
    return wc_HmacFinal(&hmac, tag);
}

int main(void) {
    byte key[16] = {0}, tag[WC_MAX_DIGEST_SIZE];
    mac(WC_MD5, key, sizeof key, tag);
    printf("%02x\n", tag[0]);
    return 0;
}
