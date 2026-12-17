#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

typedef const EVP_MD *(*md_fn)(void);
static md_fn legacy_md = EVP_md5;

int main(int argc, char **argv) {
    unsigned char out[EVP_MAX_MD_SIZE];
    unsigned int len = 0;
    EVP_MD_CTX *ctx = EVP_MD_CTX_new();
    if (argc < 2 || ctx == NULL)
        return 1;
    EVP_DigestInit_ex(ctx, legacy_md(), NULL);
    EVP_DigestUpdate(ctx, argv[1], strlen(argv[1]));
    EVP_DigestFinal_ex(ctx, out, &len);
    EVP_MD_CTX_free(ctx);
    printf("%u\n", len);
    return 0;
}
