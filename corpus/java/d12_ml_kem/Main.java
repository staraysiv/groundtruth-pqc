package d12_ml_kem;

import java.security.KeyPairGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("ML-KEM-768");
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
