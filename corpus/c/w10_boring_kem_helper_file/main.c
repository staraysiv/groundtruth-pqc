#include <stdio.h>
#include "kem.h"

int main(void) {
    uint8_t key[32];
    if (!session_key(key)) return 1;
    printf("%u\n", key[0]);
    return 0;
}
