#include <oqs/oqs.h>
#include <stdio.h>

#include <stdlib.h>

int main(void) {
    const char *name = getenv("PQ_KEM");
    if (name == NULL) name = "ML-KEM-768";
    OQS_KEM *kem = OQS_KEM_new(name);
    if (kem == NULL) return 1;
    printf("%s\n", kem->method_name);
    OQS_KEM_free(kem);
    return 0;
}
