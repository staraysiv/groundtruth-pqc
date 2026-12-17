package w09_static_field_init;

import java.security.KeyPairGenerator;
import java.security.Signature;

public class Main {
    private static String signatureAlgorithm;

    static void configure() {
        signatureAlgorithm = "SHA1withRSA";
    }

    public static void main(String[] args) throws Exception {
        configure();
        Signature sig = Signature.getInstance(signatureAlgorithm);
        KeyPairGenerator kpg = KeyPairGenerator.getInstance(sig.getAlgorithm().substring(8));
        sig.initSign(kpg.generateKeyPair().getPrivate());
        sig.update(args[0].getBytes());
        System.out.println(sig.sign().length);
    }
}
