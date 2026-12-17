#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/random.h>
#include <wolfssl/wolfcrypt/wc_mlkem.h>
#include <stdio.h>

int main(void) {
    WC_RNG rng;
    MlKemKey key;
    byte ct[WC_ML_KEM_768_CIPHER_TEXT_SIZE], ss[WC_ML_KEM_SS_SZ];
    wc_InitRng(&rng);
    wc_MlKemKey_Init(&key, WC_ML_KEM_768, NULL, INVALID_DEVID);
    wc_MlKemKey_MakeKey(&key, &rng);
    wc_MlKemKey_Encapsulate(&key, ct, ss, &rng);
    printf("%02x\n", ss[0]);
    return 0;
}
