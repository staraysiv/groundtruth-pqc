package w12_field_other_class;

import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;

public class Main {
    public static void main(String[] args) throws Exception {
        Settings settings = new Settings();
        SecretKeyFactory f = SecretKeyFactory.getInstance(settings.kdf);
        byte[] key = f.generateSecret(new PBEKeySpec(args[0].toCharArray(), settings.salt, settings.iterations, 256)).getEncoded();
        System.out.println(key.length);
    }
}
