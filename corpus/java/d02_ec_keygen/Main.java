package d02_ec_keygen;

import java.security.KeyPairGenerator;
import java.security.spec.ECGenParameterSpec;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("EC");
        kpg.initialize(new ECGenParameterSpec("secp256r1"));
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
