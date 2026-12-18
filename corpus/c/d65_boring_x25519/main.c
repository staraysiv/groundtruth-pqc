#include <stdint.h>
#include <stdio.h>
#include <openssl/curve25519.h>

int main(void) {
    uint8_t a_pub[32], a_priv[32], b_pub[32], b_priv[32], shared[32];
    X25519_keypair(a_pub, a_priv);
    X25519_keypair(b_pub, b_priv);
    if (!X25519(shared, a_priv, b_pub)) return 1;
    printf("%u\n", shared[0]);
    return 0;
}
