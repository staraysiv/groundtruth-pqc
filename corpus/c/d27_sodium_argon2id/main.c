#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char key[32], salt[crypto_pwhash_SALTBYTES];
    if (sodium_init() < 0) return 1;
    randombytes_buf(salt, sizeof salt);
    if (crypto_pwhash(key, sizeof key, "hunter2", 7, salt, crypto_pwhash_OPSLIMIT_INTERACTIVE,
                      crypto_pwhash_MEMLIMIT_INTERACTIVE, crypto_pwhash_ALG_ARGON2ID13) != 0) return 1;
    printf("%u\n", key[0]);
    return 0;
}
