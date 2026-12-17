#include <sodium.h>
#include <stdio.h>

#include "vault.h"

int vault_seal(unsigned char *out, const unsigned char *in, unsigned long long len) {
    static unsigned char key[crypto_secretstream_xchacha20poly1305_KEYBYTES];
    unsigned char header[crypto_secretstream_xchacha20poly1305_HEADERBYTES];
    crypto_secretstream_xchacha20poly1305_state st;
    crypto_secretstream_xchacha20poly1305_init_push(&st, header, key);
    return crypto_secretstream_xchacha20poly1305_push(&st, out, NULL, in, len, NULL, 0, 0);
}
