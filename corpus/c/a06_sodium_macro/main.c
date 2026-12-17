#include <sodium.h>
#include <stdio.h>

#define seal_detached crypto_aead_aes256gcm_encrypt_detached

int main(void) {
    unsigned char key[32] = {0}, nonce[12] = {0}, out[6], mac[16];
    unsigned long long mac_len;
    if (sodium_init() < 0) return 1;
    seal_detached(out, mac, &mac_len, (const unsigned char *)"ledger", 6, NULL, 0, NULL, nonce, key);
    printf("%llu\n", mac_len);
    return 0;
}
