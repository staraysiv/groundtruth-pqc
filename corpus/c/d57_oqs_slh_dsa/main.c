#include <oqs/oqs.h>
#include <stdio.h>

int main(void) {
    uint8_t pk[OQS_SIG_slh_dsa_pure_sha2_128s_length_public_key];
    uint8_t sk[OQS_SIG_slh_dsa_pure_sha2_128s_length_secret_key];
    if (OQS_SIG_slh_dsa_pure_sha2_128s_keypair(pk, sk) != OQS_SUCCESS) return 1;
    printf("%u\n", pk[0]);
    return 0;
}
