package d13_ml_dsa;

import java.security.KeyPairGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("ML-DSA-65");
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
