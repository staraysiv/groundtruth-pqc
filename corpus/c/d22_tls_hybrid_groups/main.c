#include <stdio.h>
#include <string.h>
#include <openssl/ssl.h>

int main(void) {
    SSL_CTX *ctx = SSL_CTX_new(TLS_client_method());
    if (ctx == NULL)
        return 1;
    SSL_CTX_set_min_proto_version(ctx, TLS1_3_VERSION);
    if (!SSL_CTX_set1_groups_list(ctx, "X25519MLKEM768:X25519"))
        return 1;
    puts("groups set");
    SSL_CTX_free(ctx);
    return 0;
}
