#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>
#include <openssl/hmac.h>

int main(int argc, char **argv) {
    unsigned char out[EVP_MAX_MD_SIZE];
    unsigned int len = 0;
    if (argc < 3)
        return 1;
    HMAC(EVP_sha256(), argv[1], (int)strlen(argv[1]), (const unsigned char *)argv[2], strlen(argv[2]), out, &len);
    printf("%u\n", len);
    return 0;
}
