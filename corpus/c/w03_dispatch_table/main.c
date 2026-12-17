#include <stdio.h>
#include <string.h>
#include <openssl/evp.h>

struct profile {
    const char *name;
    const EVP_MD *(*md)(void);
};

static const struct profile profiles[] = {
    {"legacy", EVP_md5},
    {"modern", EVP_sha256},
};

int main(int argc, char **argv) {
    unsigned char out[EVP_MAX_MD_SIZE];
    unsigned int len = 0;
    if (argc < 3)
        return 1;
    for (size_t i = 0; i < sizeof profiles / sizeof profiles[0]; i++)
        if (strcmp(profiles[i].name, argv[1]) == 0)
            EVP_Digest(argv[2], strlen(argv[2]), out, &len, profiles[i].md(), NULL);
    printf("%u\n", len);
    return 0;
}
