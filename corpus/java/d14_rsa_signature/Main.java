package d14_rsa_signature;

import java.security.KeyPair;
import java.security.Signature;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPair kp = Keys.load();
        Signature s = Signature.getInstance("SHA256withRSA");
        s.initSign(kp.getPrivate());
        s.update(args[0].getBytes());
        System.out.println(s.sign().length);
    }
}

class Keys {
    static KeyPair load() throws Exception {
        var kpg = java.security.KeyPairGenerator.getInstance(System.getenv("KEY_TYPE"));
        return kpg.generateKeyPair();
    }
}
