#include <psa/crypto.h>
#include <stdio.h>

int main(void) {
    psa_key_attributes_t attr = PSA_KEY_ATTRIBUTES_INIT;
    psa_key_id_t key;
    uint8_t secret[32] = {0}, tag[32];
    size_t tag_len;
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_set_key_usage_flags(&attr, PSA_KEY_USAGE_SIGN_MESSAGE);
    psa_set_key_type(&attr, PSA_KEY_TYPE_HMAC);
    psa_set_key_algorithm(&attr, PSA_ALG_HMAC(PSA_ALG_SHA_256));
    if (psa_import_key(&attr, secret, sizeof secret, &key) != PSA_SUCCESS) return 1;
    psa_mac_compute(key, PSA_ALG_HMAC(PSA_ALG_SHA_256), (const uint8_t *)"payload", 7, tag, sizeof tag, &tag_len);
    printf("%u\n", tag[0]);
    return 0;
}
