package c02_properties_file;

import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;
import java.io.FileReader;
import java.util.Properties;

public class Main {
    public static void main(String[] args) throws Exception {
        Properties p = new Properties();
        try (var r = new FileReader("crypto.properties")) {
            p.load(r);
        }
        String transform = p.getProperty("cipher.transformation");
        var key = new SecretKeySpec(new byte[8], transform.split("/")[0]);
        Cipher c = Cipher.getInstance(transform);
        c.init(Cipher.ENCRYPT_MODE, key);
        System.out.println(c.doFinal(args[0].getBytes()).length);
    }
}
