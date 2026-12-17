#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/des3.h>
#include <stdio.h>

int main(void) {
    Des3 des;
    byte key[24] = {0}, iv[8] = {0}, out[8];
    wc_Des3Init(&des, NULL, INVALID_DEVID);
    wc_Des3_SetKey(&des, key, iv, DES_ENCRYPTION);
    wc_Des3_CbcEncrypt(&des, out, (const byte *)"8 bytes!", 8);
    printf("%u\n", out[0]);
    return 0;
}
