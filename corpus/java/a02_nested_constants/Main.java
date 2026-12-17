package a02_nested_constants;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;

public class Main {
    static final class Algorithms {
        static final String BULK = "AES/CBC/PKCS5Padding";
        static final String KEY = BULK.substring(0, BULK.indexOf('/'));
    }

    public static void main(String[] args) throws Exception {
        var key = KeyGenerator.getInstance(Algorithms.KEY).generateKey();
        Cipher c = Cipher.getInstance(Algorithms.BULK);
        c.init(Cipher.ENCRYPT_MODE, key);
        System.out.println(c.doFinal(args[0].getBytes()).length);
    }
}
