package c01_env_default;

import java.security.KeyPairGenerator;
import java.security.Signature;
import java.util.Optional;

public class Main {
    public static void main(String[] args) throws Exception {
        String alg = Optional.ofNullable(System.getenv("SIGNING_ALG")).orElse("SHA1withRSA");
        String keyType = alg.substring(alg.indexOf("with") + 4);
        var kp = KeyPairGenerator.getInstance(keyType).generateKeyPair();
        Signature s = Signature.getInstance(alg);
        s.initSign(kp.getPrivate());
        s.update(args[0].getBytes());
        System.out.println(s.sign().length);
    }
}
