package d03_ed25519;

import java.security.KeyPairGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("Ed25519");
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
