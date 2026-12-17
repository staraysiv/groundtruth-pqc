#include <psa/crypto.h>
#include <stdio.h>

int main(void) {
    psa_key_attributes_t attr = PSA_KEY_ATTRIBUTES_INIT;
    psa_key_id_t key;
    uint8_t peer[32] = {9}, shared[32];
    size_t shared_len;
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_set_key_usage_flags(&attr, PSA_KEY_USAGE_DERIVE);
    psa_set_key_type(&attr, PSA_KEY_TYPE_ECC_KEY_PAIR(PSA_ECC_FAMILY_MONTGOMERY));
    psa_set_key_bits(&attr, 255);
    psa_set_key_algorithm(&attr, PSA_ALG_ECDH);
    if (psa_generate_key(&attr, &key) != PSA_SUCCESS) return 1;
    psa_raw_key_agreement(PSA_ALG_ECDH, key, peer, sizeof peer, shared, sizeof shared, &shared_len);
    printf("%zu\n", shared_len);
    return 0;
}
