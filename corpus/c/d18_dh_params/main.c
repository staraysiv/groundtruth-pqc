#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>
#include <openssl/dh.h>

int main(void) {
    EVP_PKEY *params = NULL;
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new_from_name(NULL, "DH", NULL);
    if (ctx == NULL || EVP_PKEY_paramgen_init(ctx) <= 0)
        return 1;
    EVP_PKEY_CTX_set_dh_paramgen_prime_len(ctx, 2048);
    EVP_PKEY_paramgen(ctx, &params);
    printf("%d\n", EVP_PKEY_get_bits(params));
    EVP_PKEY_free(params);
    EVP_PKEY_CTX_free(ctx);
    return 0;
}
