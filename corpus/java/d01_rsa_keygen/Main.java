package d01_rsa_keygen;

import java.security.KeyPairGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("RSA");
        kpg.initialize(2048);
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
