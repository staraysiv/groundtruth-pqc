#include <stdint.h>
#include <stdio.h>
#include <openssl/ssl.h>

int main(void) {
    static const uint16_t groups[] = {SSL_GROUP_X25519_MLKEM768, SSL_GROUP_X25519};
    SSL_CTX *ctx = SSL_CTX_new(TLS_method());
    if (!ctx || !SSL_CTX_set1_group_ids(ctx, groups, 2)) return 1;
    puts("groups set");
    SSL_CTX_free(ctx);
    return 0;
}
