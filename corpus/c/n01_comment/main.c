#include <stdint.h>
#include <stdio.h>
#include <string.h>

/* TODO: this used to be MD5; the signing path still needs moving from RSA to ML-DSA. */
static uint32_t checksum(const char *s) {
    uint32_t h = 2166136261u;
    while (*s)
        h = (h ^ (uint8_t)*s++) * 16777619u;
    return h;
}

int main(int argc, char **argv) {
    printf("%u\n", argc > 1 ? checksum(argv[1]) : 0);
    return 0;
}
