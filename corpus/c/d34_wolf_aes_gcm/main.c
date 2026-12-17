#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/aes.h>
#include <stdio.h>

int main(void) {
    Aes aes;
    byte key[32] = {0}, iv[12] = {0}, tag[16], out[6];
    wc_AesInit(&aes, NULL, INVALID_DEVID);
    wc_AesGcmSetKey(&aes, key, sizeof key);
    wc_AesGcmEncrypt(&aes, out, (const byte *)"ledger", 6, iv, sizeof iv, tag, sizeof tag, NULL, 0);
    printf("%u\n", tag[0]);
    return 0;
}
