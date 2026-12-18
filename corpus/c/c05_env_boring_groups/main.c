#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <openssl/ssl.h>

int main(void) {
    const char *groups = getenv("TLS_GROUPS");
    if (!groups) groups = "X25519MLKEM768:X25519";
    SSL_CTX *ctx = SSL_CTX_new(TLS_method());
    if (!ctx || !SSL_CTX_set1_groups_list(ctx, groups)) return 1;
    printf("groups: %s\n", groups);
    SSL_CTX_free(ctx);
    return 0;
}
