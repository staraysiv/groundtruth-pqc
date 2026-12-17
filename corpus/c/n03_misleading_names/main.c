#include <stdio.h>
#include <string.h>

struct rsa_record {
    char md5_column[33];
};

static unsigned long sha256_like(const char *s) {
    unsigned long h = 5381;
    while (*s)
        h = h * 33 + (unsigned char)*s++;
    return h;
}

int main(int argc, char **argv) {
    struct rsa_record r = {{0}};
    if (argc > 1)
        strncpy(r.md5_column, argv[1], sizeof r.md5_column - 1);
    printf("%lu\n", sha256_like(r.md5_column));
    return 0;
}
