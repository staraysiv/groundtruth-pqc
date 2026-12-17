package d08_dh_params;

import java.security.KeyPairGenerator;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("DH");
        kpg.initialize(2048);
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
