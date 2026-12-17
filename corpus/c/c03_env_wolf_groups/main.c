#include <wolfssl/options.h>
#include <wolfssl/ssl.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    const char *groups = getenv("TLS_GROUPS");
    WOLFSSL_CTX *ctx;
    if (groups == NULL) groups = "secp256r1";
    wolfSSL_Init();
    ctx = wolfSSL_CTX_new(wolfTLSv1_3_client_method());
    wolfSSL_CTX_set1_groups_list(ctx, (char *)groups);
    printf("%s\n", groups);
    return 0;
}
