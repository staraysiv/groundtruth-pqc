#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

static unsigned int digest(const EVP_MD *md, const char *text, unsigned char *out) {
    unsigned int len = 0;
    EVP_Digest(text, strlen(text), out, &len, md, NULL);
    return len;
}

int main(int argc, char **argv) {
    unsigned char out[EVP_MAX_MD_SIZE];
    if (argc < 2)
        return 1;
    printf("%u\n", digest(EVP_md5(), argv[1], out));
    return 0;
}
