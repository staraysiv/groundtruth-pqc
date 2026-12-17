#include <stdio.h>
#include "vault.h"

int main(void) {
    unsigned char sealed[64];
    printf("%d\n", vault_seal(sealed, (const unsigned char *)"api key", 7));
    return 0;
}
