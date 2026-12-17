#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <openssl/evp.h>

int main(int argc, char **argv) {
    unsigned char out[EVP_MAX_MD_SIZE];
    unsigned int len = 0;
    const char *name = getenv("APP_DIGEST");
    if (name == NULL)
        name = "SHA1";
    EVP_MD *md = EVP_MD_fetch(NULL, name, NULL);
    if (argc < 2 || md == NULL)
        return 1;
    EVP_Digest(argv[1], strlen(argv[1]), out, &len, md, NULL);
    EVP_MD_free(md);
    printf("%u\n", len);
    return 0;
}
