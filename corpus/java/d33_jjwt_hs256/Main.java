package d33_jjwt_hs256;

import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.MacAlgorithm;
import javax.crypto.SecretKey;

public class Main {
    public static void main(String[] args) throws Exception {
        MacAlgorithm alg = Jwts.SIG.HS256;
        SecretKey key = alg.key().build();
        System.out.println(Jwts.builder().subject(args[0]).signWith(key, alg).compact());
    }
}
