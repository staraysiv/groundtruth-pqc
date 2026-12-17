#include <psa/crypto.h>
#include <stdio.h>

int main(void) {
    psa_key_derivation_operation_t op = PSA_KEY_DERIVATION_OPERATION_INIT;
    uint8_t ikm[32] = {0}, okm[32];
    if (psa_crypto_init() != PSA_SUCCESS) return 1;
    psa_key_derivation_setup(&op, PSA_ALG_HKDF(PSA_ALG_SHA_384));
    psa_key_derivation_input_bytes(&op, PSA_KEY_DERIVATION_INPUT_SALT, NULL, 0);
    psa_key_derivation_input_bytes(&op, PSA_KEY_DERIVATION_INPUT_SECRET, ikm, sizeof ikm);
    psa_key_derivation_input_bytes(&op, PSA_KEY_DERIVATION_INPUT_INFO, (const uint8_t *)"session", 7);
    psa_key_derivation_output_bytes(&op, okm, sizeof okm);
    printf("%u\n", okm[0]);
    return 0;
}
