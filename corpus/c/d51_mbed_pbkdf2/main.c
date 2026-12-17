#include <psa/crypto.h>
#include <stdio.h>

int main(void) {
    psa_key_derivation_operation_t op = PSA_KEY_DERIVATION_OPERATION_INIT;
    uint8_t salt[16] = {0}, key[32];
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_key_derivation_setup(&op, PSA_ALG_PBKDF2_HMAC(PSA_ALG_SHA_256));
    psa_key_derivation_input_integer(&op, PSA_KEY_DERIVATION_INPUT_COST, 600000);
    psa_key_derivation_input_bytes(&op, PSA_KEY_DERIVATION_INPUT_SALT, salt, sizeof salt);
    psa_key_derivation_input_bytes(&op, PSA_KEY_DERIVATION_INPUT_PASSWORD, (const uint8_t *)"hunter2", 7);
    psa_key_derivation_output_bytes(&op, key, sizeof key);
    printf("%u\n", key[0]);
    return 0;
}
