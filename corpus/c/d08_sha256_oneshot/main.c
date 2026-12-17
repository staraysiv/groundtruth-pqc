#include <stdio.h>
#include <string.h>
#include <openssl/sha.h>

int main(int argc, char **argv) {
    unsigned char out[SHA256_DIGEST_LENGTH];
    if (argc < 2)
        return 1;
    SHA256((const unsigned char *)argv[1], strlen(argv[1]), out);
    printf("%02x\n", out[0]);
    return 0;
}
