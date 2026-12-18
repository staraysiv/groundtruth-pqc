"""Rollout notes for the key-management migration. No keys are made here."""

PLAN = {
    "signing": "move to ML_DSA_65 keysets once Tink ships them for Python",
    "storage": "AES256_GCM keysets, rotate yearly",
    "sharing": "DHKEM_X25519_HKDF_SHA256 hybrid encryption for partner exports",
}

keyset_handle = "gcp-kms://projects/demo/locations/global/keyRings/ring/cryptoKeys/key"

for team, step in PLAN.items():
    print(f"{team}: {step}")
print(keyset_handle)
