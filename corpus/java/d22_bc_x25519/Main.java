package d22_bc_x25519;

import java.security.SecureRandom;
import org.bouncycastle.crypto.agreement.X25519Agreement;
import org.bouncycastle.crypto.generators.X25519KeyPairGenerator;
import org.bouncycastle.crypto.params.X25519KeyGenerationParameters;

public class Main {
    public static void main(String[] args) throws Exception {
        X25519KeyPairGenerator gen = new X25519KeyPairGenerator();
        gen.init(new X25519KeyGenerationParameters(new SecureRandom()));
        var mine = gen.generateKeyPair();
        var theirs = gen.generateKeyPair();
        X25519Agreement agreement = new X25519Agreement();
        agreement.init(mine.getPrivate());
        byte[] secret = new byte[agreement.getAgreementSize()];
        agreement.calculateAgreement(theirs.getPublic(), secret, 0);
        System.out.println(secret.length);
    }
}
