package d26_bc_ml_dsa;

import java.security.SecureRandom;
import org.bouncycastle.crypto.generators.MLDSAKeyPairGenerator;
import org.bouncycastle.crypto.params.MLDSAKeyGenerationParameters;
import org.bouncycastle.crypto.params.MLDSAParameters;
import org.bouncycastle.crypto.signers.MLDSASigner;

public class Main {
    public static void main(String[] args) throws Exception {
        MLDSAKeyPairGenerator gen = new MLDSAKeyPairGenerator();
        gen.init(new MLDSAKeyGenerationParameters(new SecureRandom(), MLDSAParameters.ml_dsa_65));
        MLDSASigner signer = new MLDSASigner();
        signer.init(true, gen.generateKeyPair().getPrivate());
        byte[] msg = args[0].getBytes();
        signer.update(msg, 0, msg.length);
        System.out.println(signer.generateSignature().length);
    }
}
