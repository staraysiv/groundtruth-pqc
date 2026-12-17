#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>
#include "keys.h"

int main(void) {
    EVP_PKEY *key = new_signing_key();
    if (key == NULL)
        return 1;
    printf("%d\n", EVP_PKEY_get_bits(key));
    EVP_PKEY_free(key);
    return 0;
}
