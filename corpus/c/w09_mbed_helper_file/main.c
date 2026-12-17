#include <stdio.h>
#include "tagger.h"

int main(void) {
    unsigned char tag[16];
    if (tag_message(tag, (const unsigned char *)"payload", 7) != 0) return 1;
    printf("%u\n", tag[0]);
    return 0;
}
