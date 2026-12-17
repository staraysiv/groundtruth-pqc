package d38_auth0_ecdsa256;

import com.auth0.jwt.JWT;
import com.auth0.jwt.algorithms.Algorithm;
import java.security.interfaces.ECPrivateKey;
import java.security.interfaces.ECPublicKey;

public class Main {
    public static String sign(ECPublicKey pub, ECPrivateKey priv, String subject) {
        Algorithm alg = Algorithm.ECDSA256(pub, priv);
        return JWT.create().withSubject(subject).sign(alg);
    }
}
