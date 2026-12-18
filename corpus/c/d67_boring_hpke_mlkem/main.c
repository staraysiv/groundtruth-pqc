#include <stdint.h>
#include <stdio.h>
#include <openssl/hpke.h>

int main(void) {
    static uint8_t pub[EVP_HPKE_MAX_PUBLIC_KEY_LENGTH], enc[EVP_HPKE_MAX_ENC_LENGTH];
    uint8_t out[64];
    size_t pub_len, enc_len, out_len;
    EVP_HPKE_KEY *key = EVP_HPKE_KEY_new();
    EVP_HPKE_CTX *ctx = EVP_HPKE_CTX_new();
    if (!EVP_HPKE_KEY_generate(key, EVP_hpke_mlkem768())) return 1;
    EVP_HPKE_KEY_public_key(key, pub, &pub_len, sizeof pub);
    if (!EVP_HPKE_CTX_setup_sender(ctx, enc, &enc_len, sizeof enc, EVP_hpke_mlkem768(),
                                   EVP_hpke_hkdf_sha256(), EVP_hpke_aes_256_gcm(), pub, pub_len, NULL, 0)) return 1;
    EVP_HPKE_CTX_seal(ctx, out, &out_len, sizeof out, (const uint8_t *)"ledger", 6, NULL, 0);
    printf("%zu\n", out_len);
    EVP_HPKE_CTX_free(ctx);
    EVP_HPKE_KEY_free(key);
    return 0;
}
