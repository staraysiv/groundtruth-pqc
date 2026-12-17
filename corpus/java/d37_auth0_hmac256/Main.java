package d37_auth0_hmac256;

import com.auth0.jwt.JWT;
import com.auth0.jwt.algorithms.Algorithm;

public class Main {
    public static void main(String[] args) throws Exception {
        Algorithm alg = Algorithm.HMAC256(args[0]);
        System.out.println(JWT.create().withIssuer("groundtruth").sign(alg));
    }
}
