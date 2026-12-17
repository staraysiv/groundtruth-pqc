package d41_nimbus_jwe_rsa_oaep;

import com.nimbusds.jose.EncryptionMethod;
import com.nimbusds.jose.JOSEException;
import com.nimbusds.jose.JWEAlgorithm;
import com.nimbusds.jose.JWEHeader;
import com.nimbusds.jose.JWEObject;
import com.nimbusds.jose.Payload;
import com.nimbusds.jose.crypto.RSAEncrypter;
import java.security.interfaces.RSAPublicKey;

public class Main {
    public static String encrypt(RSAPublicKey key, String claims) throws JOSEException {
        JWEAlgorithm keyAlg = JWEAlgorithm.RSA_OAEP_256;
        EncryptionMethod enc = EncryptionMethod.A256GCM;
        JWEObject jwe = new JWEObject(new JWEHeader(keyAlg, enc), new Payload(claims));
        jwe.encrypt(new RSAEncrypter(key));
        return jwe.serialize();
    }
}
