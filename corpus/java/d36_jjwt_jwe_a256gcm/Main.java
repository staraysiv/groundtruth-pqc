package d36_jjwt_jwe_a256gcm;

import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.AeadAlgorithm;
import javax.crypto.SecretKey;

public class Main {
    public static void main(String[] args) throws Exception {
        AeadAlgorithm enc = Jwts.ENC.A256GCM;
        SecretKey key = enc.key().build();
        System.out.println(Jwts.builder().subject(args[0]).encryptWith(key, enc).compact());
    }
}
