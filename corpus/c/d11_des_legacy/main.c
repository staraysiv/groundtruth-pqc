#include <stdio.h>
#include <string.h>
#include <openssl/des.h>

int main(void) {
    DES_cblock key = {0}, in = {0}, out;
    DES_key_schedule schedule;
    DES_set_odd_parity(&key);
    DES_set_key_unchecked(&key, &schedule);
    DES_ecb_encrypt(&in, &out, &schedule, DES_ENCRYPT);
    printf("%02x\n", out[0]);
    return 0;
}
