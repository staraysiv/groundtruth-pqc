#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

static const char *const KEM_ALG = "ML-KEM-768";

int main(void) {
    EVP_PKEY *key = EVP_PKEY_Q_keygen(NULL, NULL, KEM_ALG);
    if (key == NULL)
        return 1;
    printf("%d\n", EVP_PKEY_get_bits(key));
    EVP_PKEY_free(key);
    return 0;
}
