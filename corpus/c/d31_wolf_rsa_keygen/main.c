#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/random.h>
#include <wolfssl/wolfcrypt/rsa.h>
#include <stdio.h>

int main(void) {
    WC_RNG rng;
    RsaKey key;
    wc_InitRng(&rng);
    wc_InitRsaKey(&key, NULL);
    if (wc_MakeRsaKey(&key, 2048, WC_RSA_EXPONENT, &rng) != 0) return 1;
    printf("%d\n", wc_RsaEncryptSize(&key));
    return 0;
}
