package w08_field_setter;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        Encryptor enc = new Encryptor();
        enc.setTransformation("DES/CBC/PKCS5Padding");
        enc.setKeyAlgorithm("DES");
        System.out.println(enc.encrypt(args[0].getBytes()).length);
    }
}

class Encryptor {
    private String transformation;
    private String keyAlgorithm;

    void setTransformation(String t) { transformation = t; }
    void setKeyAlgorithm(String k) { keyAlgorithm = k; }

    byte[] encrypt(byte[] data) throws Exception {
        Cipher cipher = Cipher.getInstance(transformation);
        cipher.init(Cipher.ENCRYPT_MODE, KeyGenerator.getInstance(keyAlgorithm).generateKey());
        return cipher.doFinal(data);
    }
}
