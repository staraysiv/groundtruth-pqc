#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char key[crypto_auth_hmacsha256_KEYBYTES], tag[crypto_auth_hmacsha256_BYTES];
    if (sodium_init() < 0) return 1;
    crypto_auth_hmacsha256_keygen(key);
    crypto_auth_hmacsha256(tag, (const unsigned char *)"payload", 7, key);
    printf("%u\n", tag[0]);
    return 0;
}
