package d21_bc_ed25519;

import java.security.SecureRandom;
import org.bouncycastle.crypto.generators.Ed25519KeyPairGenerator;
import org.bouncycastle.crypto.params.Ed25519KeyGenerationParameters;
import org.bouncycastle.crypto.signers.Ed25519Signer;

public class Main {
    public static void main(String[] args) throws Exception {
        Ed25519KeyPairGenerator gen = new Ed25519KeyPairGenerator();
        gen.init(new Ed25519KeyGenerationParameters(new SecureRandom()));
        Ed25519Signer signer = new Ed25519Signer();
        signer.init(true, gen.generateKeyPair().getPrivate());
        byte[] msg = args[0].getBytes();
        signer.update(msg, 0, msg.length);
        System.out.println(signer.generateSignature().length);
    }
}
