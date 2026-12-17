package w10_field_builder;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        CryptoConfig cfg = new CryptoConfig.Builder().cipher("AES/ECB/PKCS5Padding").keyBits(128).build();
        Cipher cipher = Cipher.getInstance(cfg.cipher);
        KeyGenerator kg = KeyGenerator.getInstance(cfg.cipher.split("/")[0]);
        kg.init(cfg.keyBits);
        cipher.init(Cipher.ENCRYPT_MODE, kg.generateKey());
        System.out.println(cipher.doFinal(args[0].getBytes()).length);
    }
}

class CryptoConfig {
    final String cipher;
    final int keyBits;

    private CryptoConfig(Builder b) { cipher = b.cipher; keyBits = b.keyBits; }

    static class Builder {
        private String cipher;
        private int keyBits;

        Builder cipher(String c) { cipher = c; return this; }
        Builder keyBits(int k) { keyBits = k; return this; }
        CryptoConfig build() { return new CryptoConfig(this); }
    }
}
