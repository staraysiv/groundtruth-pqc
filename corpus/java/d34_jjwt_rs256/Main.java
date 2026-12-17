package d34_jjwt_rs256;

import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.SignatureAlgorithm;
import java.security.KeyPair;

public class Main {
    public static void main(String[] args) throws Exception {
        SignatureAlgorithm alg = Jwts.SIG.RS256;
        KeyPair pair = alg.keyPair().build();
        System.out.println(Jwts.builder().subject(args[0]).signWith(pair.getPrivate(), alg).compact());
    }
}
