package a04_key_algorithm;

import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;
import java.security.Key;

public class Main {
    public static void main(String[] args) throws Exception {
        Key key = new SecretKeySpec(new byte[16], "AES");
        Cipher c = Cipher.getInstance(key.getAlgorithm());
        c.init(Cipher.ENCRYPT_MODE, key);
        System.out.println(c.doFinal(args[0].getBytes()).length);
    }
}
