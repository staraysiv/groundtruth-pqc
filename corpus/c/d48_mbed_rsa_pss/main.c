#include <psa/crypto.h>
#include <stdio.h>

int main(void) {
    psa_key_attributes_t attr = PSA_KEY_ATTRIBUTES_INIT;
    psa_key_id_t key;
    uint8_t hash[32] = {0}, sig[256];
    size_t sig_len;
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_set_key_usage_flags(&attr, PSA_KEY_USAGE_SIGN_HASH);
    psa_set_key_type(&attr, PSA_KEY_TYPE_RSA_KEY_PAIR);
    psa_set_key_bits(&attr, 2048);
    psa_set_key_algorithm(&attr, PSA_ALG_RSA_PSS(PSA_ALG_SHA_256));
    if (psa_generate_key(&attr, &key) != PSA_SUCCESS) return 1;
    psa_sign_hash(key, PSA_ALG_RSA_PSS(PSA_ALG_SHA_256), hash, sizeof hash, sig, sizeof sig, &sig_len);
    printf("%zu\n", sig_len);
    return 0;
}
