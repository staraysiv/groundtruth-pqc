#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

int main(void) {
    char line[128], name[64] = "";
    FILE *f = fopen("crypto.conf", "r");
    if (f == NULL)
        return 1;
    while (fgets(line, sizeof line, f))
        sscanf(line, "cipher = %63s", name);
    fclose(f);
    const EVP_CIPHER *cipher = EVP_get_cipherbyname(name);
    printf("%d\n", cipher != NULL ? EVP_CIPHER_get_key_length(cipher) : 0);
    return 0;
}
