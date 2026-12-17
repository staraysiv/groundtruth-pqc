#include <oqs/oqs.h>
#include <stdio.h>

int main(void) {
    OQS_KEM *kem = OQS_KEM_new(OQS_KEM_alg_ml_kem_768);
    if (kem == NULL) return 1;
    uint8_t pk[OQS_KEM_ml_kem_768_length_public_key], sk[OQS_KEM_ml_kem_768_length_secret_key];
    uint8_t ct[OQS_KEM_ml_kem_768_length_ciphertext], ss[OQS_KEM_ml_kem_768_length_shared_secret];
    OQS_KEM_keypair(kem, pk, sk);
    OQS_KEM_encaps(kem, ct, ss, pk);
    printf("%u\n", ss[0]);
    OQS_KEM_free(kem);
    return 0;
}
