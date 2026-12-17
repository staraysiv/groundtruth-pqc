package d25_bc_ml_kem;

import java.security.SecureRandom;
import org.bouncycastle.crypto.generators.MLKEMKeyPairGenerator;
import org.bouncycastle.crypto.kems.MLKEMGenerator;
import org.bouncycastle.crypto.params.MLKEMKeyGenerationParameters;
import org.bouncycastle.crypto.params.MLKEMParameters;

public class Main {
    public static void main(String[] args) throws Exception {
        MLKEMKeyPairGenerator gen = new MLKEMKeyPairGenerator();
        gen.init(new MLKEMKeyGenerationParameters(new SecureRandom(), MLKEMParameters.ml_kem_768));
        var kp = gen.generateKeyPair();
        var encapsulated = new MLKEMGenerator(new SecureRandom()).generateEncapsulated(kp.getPublic());
        System.out.println(encapsulated.getSecret().length);
    }
}
