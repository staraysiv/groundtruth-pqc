#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/ecc.h>
#include <wolfssl/wolfcrypt/random.h>
#include <stdio.h>

int main(void) {
    WC_RNG rng;
    ecc_key key;
    wc_InitRng(&rng);
    wc_ecc_init(&key);
    if (wc_ecc_make_key_ex(&rng, 32, &key, ECC_SECP256R1) != 0) return 1;
    printf("%d\n", wc_ecc_size(&key));
    return 0;
}
