package d04_x25519;

import java.security.KeyPairGenerator;
import javax.crypto.KeyAgreement;

public class Main {
    public static void main(String[] args) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("X25519");
        var mine = kpg.generateKeyPair();
        var theirs = kpg.generateKeyPair();
        KeyAgreement ka = KeyAgreement.getInstance("X25519");
        ka.init(mine.getPrivate());
        ka.doPhase(theirs.getPublic(), true);
        System.out.println(ka.generateSecret().length);
    }
}
