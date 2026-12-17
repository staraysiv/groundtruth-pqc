#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

int main(int argc, char **argv) {
    unsigned char out[1024];
    if (argc < 2 || strlen(argv[1]) > 700)
        return 1;
    int n = EVP_EncodeBlock(out, (const unsigned char *)argv[1], (int)strlen(argv[1]));
    printf("%d %s\n", n, out);
    return 0;
}
