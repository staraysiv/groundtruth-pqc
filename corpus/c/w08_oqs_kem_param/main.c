#include <oqs/oqs.h>
#include <stdio.h>

static OQS_KEM *open_kem(const char *alg) {
    OQS_KEM *kem = OQS_KEM_new(alg);
    if (kem == NULL) fprintf(stderr, "unsupported: %s\n", alg);
    return kem;
}

int main(void) {
    OQS_KEM *kem = open_kem(OQS_KEM_alg_ml_kem_1024);
    if (kem == NULL) return 1;
    printf("%zu\n", kem->length_public_key);
    OQS_KEM_free(kem);
    return 0;
}
