#!/bin/sh
# Fetches the jars the Java corpus compiles against into vendor/java and checks each against
# Maven Central's published SHA-1. CI compiles the corpus against them, and the CBOMkit adapter
# scans with them; the corpus is never run.
set -e
cd "$(dirname "$0")/.." && mkdir -p vendor/java && cd vendor/java
for x in org/bouncycastle/bcprov-jdk18on:1.87 \
         org/springframework/security/spring-security-crypto:7.2.0 \
         io/jsonwebtoken/jjwt-api:0.13.0 io/jsonwebtoken/jjwt-impl:0.13.0 \
         com/auth0/java-jwt:4.6.2 com/nimbusds/nimbus-jose-jwt:10.11.1 \
         com/google/crypto/tink/tink:1.24.0 com/google/protobuf/protobuf-java:4.33.6; do
  a=${x%:*}; v=${x#*:}; f=$(basename "$a")-$v.jar; u=https://repo1.maven.org/maven2/$a/$v/$f
  [ -f "$f" ] || curl -sfL --retry 4 -o "$f" "$u" || { echo "download failed: $u"; exit 1; }
  [ "$(curl -sfL --retry 4 "$u.sha1" | cut -c1-40)" = "$(shasum -a 1 "$f" | cut -c1-40)" ] || { echo "checksum mismatch: $f"; exit 1; }
  echo "ok $f"
done
