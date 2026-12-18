"""Release notes for the signing service.

The service used RSA with SHA-256 until 2026; ML-DSA is planned next.
"""
RELEASE_NOTES = "RSA keys rotate every 90 days; SHA256 fingerprints are shown in the console."
print(RELEASE_NOTES)
