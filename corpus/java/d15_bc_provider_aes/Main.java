package d15_bc_provider_aes;

import java.security.Security;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import org.bouncycastle.jce.provider.BouncyCastleProvider;

public class Main {
    public static void main(String[] args) throws Exception {
        Security.addProvider(new BouncyCastleProvider());
        var key = KeyGenerator.getInstance("AES", "BC").generateKey();
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding", "BC");
        c.init(Cipher.ENCRYPT_MODE, key);
        System.out.println(c.doFinal(args[0].getBytes()).length);
    }
}
