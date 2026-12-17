package n07_jwt_decode_only;

import com.auth0.jwt.JWT;
import com.auth0.jwt.interfaces.DecodedJWT;

public class Main {
    public static void main(String[] args) throws Exception {
        DecodedJWT jwt = JWT.decode(args[0]);  // parse only: no signature check, no key
        System.out.println("token alg=" + jwt.getAlgorithm() + " sub=" + jwt.getSubject());
    }
}
