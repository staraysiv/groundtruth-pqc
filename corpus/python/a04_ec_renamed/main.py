from cryptography.hazmat.primitives.asymmetric.ec import SECP384R1 as Curve
from cryptography.hazmat.primitives.asymmetric.ec import generate_private_key as new_key

private_key = new_key(Curve())
