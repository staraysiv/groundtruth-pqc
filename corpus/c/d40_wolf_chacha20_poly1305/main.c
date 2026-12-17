#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/chacha20_poly1305.h>
#include <stdio.h>

int main(void) {
    byte key[32] = {0}, iv[12] = {0}, tag[16], out[6];
    wc_ChaCha20Poly1305_Encrypt(key, iv, NULL, 0, (const byte *)"ledger", 6, out, tag);
    printf("%02x\n", tag[0]);
    return 0;
}
