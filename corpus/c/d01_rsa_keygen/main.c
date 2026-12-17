#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

int main(void) {
    EVP_PKEY *key = EVP_PKEY_Q_keygen(NULL, NULL, "RSA", (size_t)2048);
    if (key == NULL)
        return 1;
    printf("%d\n", EVP_PKEY_get_bits(key));
    EVP_PKEY_free(key);
    return 0;
}
