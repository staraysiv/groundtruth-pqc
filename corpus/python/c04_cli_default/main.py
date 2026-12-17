import argparse
import hashlib

parser = argparse.ArgumentParser()
parser.add_argument("--hash", default="md5")
args = parser.parse_args()
print(hashlib.new(args.hash, b"payload").hexdigest())
