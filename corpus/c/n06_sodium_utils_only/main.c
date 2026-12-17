#include <sodium.h>
#include <stdio.h>

/* No AES or SHA-256 here: only libsodium's helpers. */
int main(void) {
    char hex[17];
    unsigned char buf[8];
    if (sodium_init() < 0) return 1;
    randombytes_buf(buf, sizeof buf);
    sodium_bin2hex(hex, sizeof hex, buf, sizeof buf);
    sodium_memzero(buf, sizeof buf);
    printf("%s rsa_disabled\n", hex);
    return 0;
}
