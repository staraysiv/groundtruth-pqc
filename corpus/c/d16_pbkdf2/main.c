#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

int main(int argc, char **argv) {
    unsigned char salt[16] = {0}, key[32];
    if (argc < 2)
        return 1;
    PKCS5_PBKDF2_HMAC(argv[1], (int)strlen(argv[1]), salt, sizeof salt, 600000, EVP_sha256(), sizeof key, key);
    printf("%02x\n", key[0]);
    return 0;
}
