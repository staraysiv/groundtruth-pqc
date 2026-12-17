#include <oqs/oqs.h>
#include <stdio.h>

int main(void) {
    OQS_SIG *sig = OQS_SIG_new(OQS_SIG_alg_ml_dsa_65);
    if (sig == NULL) return 1;
    uint8_t pk[OQS_SIG_ml_dsa_65_length_public_key], sk[OQS_SIG_ml_dsa_65_length_secret_key];
    uint8_t out[OQS_SIG_ml_dsa_65_length_signature];
    size_t out_len;
    OQS_SIG_keypair(sig, pk, sk);
    OQS_SIG_sign(sig, out, &out_len, (const uint8_t *)"release", 7, sk);
    printf("%zu\n", out_len);
    OQS_SIG_free(sig);
    return 0;
}
