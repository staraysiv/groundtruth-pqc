#include <oqs/oqs.h>
#include <stdio.h>

int main(void) {
    OQS_SIG *sig = OQS_SIG_new(OQS_SIG_alg_falcon_512);
    if (sig == NULL) return 1;
    uint8_t pk[OQS_SIG_falcon_512_length_public_key], sk[OQS_SIG_falcon_512_length_secret_key];
    OQS_SIG_keypair(sig, pk, sk);
    printf("%u\n", pk[0]);
    OQS_SIG_free(sig);
    return 0;
}
