package d20_bc_ecdsa;

import java.security.SecureRandom;
import org.bouncycastle.asn1.x9.ECNamedCurveTable;
import org.bouncycastle.asn1.x9.X9ECParameters;
import org.bouncycastle.crypto.generators.ECKeyPairGenerator;
import org.bouncycastle.crypto.params.ECDomainParameters;
import org.bouncycastle.crypto.params.ECKeyGenerationParameters;
import org.bouncycastle.crypto.signers.ECDSASigner;

public class Main {
    public static void main(String[] args) throws Exception {
        X9ECParameters curve = ECNamedCurveTable.getByName("secp256r1");
        ECKeyPairGenerator gen = new ECKeyPairGenerator();
        gen.init(new ECKeyGenerationParameters(new ECDomainParameters(curve), new SecureRandom()));
        ECDSASigner signer = new ECDSASigner();
        signer.init(true, gen.generateKeyPair().getPrivate());
        System.out.println(signer.generateSignature(new byte[32]).length);
    }
}
