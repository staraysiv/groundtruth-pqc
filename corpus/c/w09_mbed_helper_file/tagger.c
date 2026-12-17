#include <psa/crypto.h>
#include "tagger.h"

int tag_message(unsigned char *tag, const unsigned char *msg, size_t len) {
    psa_key_attributes_t attr = PSA_KEY_ATTRIBUTES_INIT;
    psa_key_id_t key;
    uint8_t secret[16] = {0};
    size_t tag_len;
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_set_key_usage_flags(&attr, PSA_KEY_USAGE_SIGN_MESSAGE);
    psa_set_key_type(&attr, PSA_KEY_TYPE_AES);
    psa_set_key_algorithm(&attr, PSA_ALG_CMAC);
    if (psa_import_key(&attr, secret, sizeof secret, &key) != PSA_SUCCESS) return 1;
    return psa_mac_compute(key, PSA_ALG_CMAC, msg, len, tag, 16, &tag_len) != PSA_SUCCESS;
}
