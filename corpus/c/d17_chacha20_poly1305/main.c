#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

int main(int argc, char **argv) {
    unsigned char key[32] = {0}, iv[12] = {0}, out[1024];
    int len = 0;
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    if (argc < 2 || ctx == NULL || strlen(argv[1]) > 512)
        return 1;
    EVP_EncryptInit_ex(ctx, EVP_chacha20_poly1305(), NULL, key, iv);
    EVP_EncryptUpdate(ctx, out, &len, (const unsigned char *)argv[1], (int)strlen(argv[1]));
    EVP_CIPHER_CTX_free(ctx);
    printf("%d\n", len);
    return 0;
}
