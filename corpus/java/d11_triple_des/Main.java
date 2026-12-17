package d11_triple_des;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        var key = KeyGenerator.getInstance("DESede").generateKey();
        Cipher c = Cipher.getInstance("DESede/CBC/PKCS5Padding");
        c.init(Cipher.ENCRYPT_MODE, key);
        System.out.println(c.doFinal(args[0].getBytes()).length);
    }
}
