#include <sodium.h>
#include <stdio.h>

int main(void) {
    unsigned char key[32], salt[crypto_pwhash_scryptsalsa208sha256_SALTBYTES] = {0};
    if (sodium_init() < 0) return 1;
    if (crypto_pwhash_scryptsalsa208sha256(key, sizeof key, "hunter2", 7, salt,
                                       crypto_pwhash_scryptsalsa208sha256_OPSLIMIT_INTERACTIVE,
                                       crypto_pwhash_scryptsalsa208sha256_MEMLIMIT_INTERACTIVE) != 0) return 1;
    printf("%u\n", key[0]);
    return 0;
}
