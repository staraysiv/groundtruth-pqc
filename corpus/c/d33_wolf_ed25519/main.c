#include <wolfssl/options.h>
#include <wolfssl/wolfcrypt/ed25519.h>
#include <wolfssl/wolfcrypt/random.h>
#include <stdio.h>

int main(void) {
    WC_RNG rng;
    ed25519_key key;
    wc_InitRng(&rng);
    wc_ed25519_init(&key);
    if (wc_ed25519_make_key(&rng, ED25519_KEY_SIZE, &key) != 0) return 1;
    printf("ok\n");
    return 0;
}
