#include <stdio.h>
#include <string.h>
#include <openssl/bn.h>
#include <openssl/rsa.h>

int main(void) {
    RSA *rsa = RSA_new();
    BIGNUM *e = BN_new();
    BN_set_word(e, RSA_F4);
    if (!RSA_generate_key_ex(rsa, 2048, e, NULL))
        return 1;
    printf("%d\n", RSA_bits(rsa));
    BN_free(e);
    RSA_free(rsa);
    return 0;
}
