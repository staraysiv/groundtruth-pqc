#include <stdio.h>
#include <string.h>
#include <openssl/ec.h>
#include <openssl/ecdsa.h>
#include <openssl/obj_mac.h>

int main(int argc, char **argv) {
    unsigned char digest[32] = {0};
    EC_KEY *key = EC_KEY_new_by_curve_name(NID_X9_62_prime256v1);
    if (argc < 1 || key == NULL || !EC_KEY_generate_key(key))
        return 1;
    ECDSA_SIG *sig = ECDSA_do_sign(digest, sizeof digest, key);
    printf("%d\n", sig != NULL);
    ECDSA_SIG_free(sig);
    EC_KEY_free(key);
    return 0;
}
