#include <psa/crypto.h>
#include <stdio.h>

int main(void) {
    psa_key_attributes_t attr = PSA_KEY_ATTRIBUTES_INIT;
    psa_key_id_t key;
    uint8_t nonce[12] = {0}, out[64];
    size_t out_len;
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_set_key_usage_flags(&attr, PSA_KEY_USAGE_ENCRYPT);
    psa_set_key_type(&attr, PSA_KEY_TYPE_CHACHA20);
    psa_set_key_bits(&attr, 256);
    psa_set_key_algorithm(&attr, PSA_ALG_CHACHA20_POLY1305);
    if (psa_generate_key(&attr, &key) != PSA_SUCCESS) return 1;
    psa_aead_encrypt(key, PSA_ALG_CHACHA20_POLY1305, nonce, sizeof nonce, NULL, 0,
                     (const uint8_t *)"ledger", 6, out, sizeof out, &out_len);
    printf("%zu\n", out_len);
    return 0;
}
