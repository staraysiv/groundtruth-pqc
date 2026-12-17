#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

static EVP_PKEY *keygen(const char *algorithm) {
    return EVP_PKEY_Q_keygen(NULL, NULL, algorithm);
}

int main(void) {
    EVP_PKEY *key = keygen("ML-DSA-65");
    if (key == NULL)
        return 1;
    printf("%d\n", EVP_PKEY_get_bits(key));
    EVP_PKEY_free(key);
    return 0;
}
