#include <stdio.h>
#include <openssl/rand.h>

int main(void) {
    unsigned char buf[16];
    if (RAND_bytes(buf, sizeof buf) != 1)
        return 1;
    printf("%02x\n", buf[0]);
    return 0;
}
