#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

struct sealer {
    const EVP_CIPHER *(*cipher)(void);
};

static const struct sealer default_sealer = {.cipher = EVP_des_ede3_cbc};

int main(int argc, char **argv) {
    unsigned char key[24] = {0}, iv[8] = {0}, out[1024];
    int len = 0;
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    if (argc < 2 || ctx == NULL || strlen(argv[1]) > 512)
        return 1;
    EVP_EncryptInit_ex(ctx, default_sealer.cipher(), NULL, key, iv);
    EVP_EncryptUpdate(ctx, out, &len, (const unsigned char *)argv[1], (int)strlen(argv[1]));
    EVP_CIPHER_CTX_free(ctx);
    printf("%d\n", len);
    return 0;
}
