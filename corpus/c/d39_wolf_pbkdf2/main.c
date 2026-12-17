#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/pwdbased.h>
#include <wolfssl/wolfcrypt/hash.h>
#include <stdio.h>

int main(void) {
    byte key[32], salt[16] = {0};
    wc_PBKDF2(key, (const byte *)"hunter2", 7, salt, sizeof salt, 600000, sizeof key, WC_SHA256);
    printf("%02x\n", key[0]);
    return 0;
}
