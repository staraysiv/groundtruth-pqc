#include <wolfssl/options.h>
#include <wolfssl/ssl.h>
#include <stdio.h>

int main(void) {
    WOLFSSL_CTX *ctx;
    wolfSSL_Init();
    ctx = wolfSSL_CTX_new(wolfTLSv1_3_client_method());
    wolfSSL_CTX_UseSupportedCurve(ctx, WOLFSSL_X25519MLKEM768);
    wolfSSL_CTX_set_cipher_list(ctx, "TLS13-AES256-GCM-SHA384");
    printf("%p\n", (void *)ctx);
    return 0;
}
