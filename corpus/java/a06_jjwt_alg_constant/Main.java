package a06_jjwt_alg_constant;

import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.MacAlgorithm;
import javax.crypto.SecretKey;

public class Main {
    private static final String TOKEN_ALG = "HS512";

    public static void main(String[] args) throws Exception {
        MacAlgorithm alg = (MacAlgorithm) Jwts.SIG.get().forKey(TOKEN_ALG);
        SecretKey key = alg.key().build();
        System.out.println(Jwts.builder().subject(args[0]).signWith(key, alg).compact());
    }
}
