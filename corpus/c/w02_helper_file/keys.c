#include "keys.h"

EVP_PKEY *new_signing_key(void) {
    return EVP_PKEY_Q_keygen(NULL, NULL, "EC", "P-384");
}
