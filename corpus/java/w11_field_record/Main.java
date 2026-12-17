package w11_field_record;

import java.security.KeyPairGenerator;

public class Main {
    record KeySpec(String algorithm, int bits) {}

    public static void main(String[] args) throws Exception {
        KeySpec spec = new KeySpec("EC", 256);
        KeyPairGenerator kpg = KeyPairGenerator.getInstance(spec.algorithm());
        kpg.initialize(spec.bits());
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
