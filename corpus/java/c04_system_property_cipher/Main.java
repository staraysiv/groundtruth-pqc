package c04_system_property_cipher;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        String transformation = System.getProperty("app.cipher", "AES/CBC/PKCS5Padding");
        String keyAlg = transformation.split("/")[0];
        Cipher c = Cipher.getInstance(transformation);
        c.init(Cipher.ENCRYPT_MODE, KeyGenerator.getInstance(keyAlg).generateKey());
        System.out.println(c.doFinal(args[0].getBytes()).length);
    }
}
