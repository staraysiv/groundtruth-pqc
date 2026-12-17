#include <oqs/oqs.h>
#include <stdio.h>

#define RELEASE_SIGNER "ML-DSA-87"

int main(void) {
    OQS_SIG *sig = OQS_SIG_new(RELEASE_SIGNER);
    if (sig == NULL) return 1;
    printf("%zu\n", sig->length_signature);
    OQS_SIG_free(sig);
    return 0;
}
