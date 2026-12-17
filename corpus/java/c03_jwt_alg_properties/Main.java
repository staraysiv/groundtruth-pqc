package c03_jwt_alg_properties;

import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.SignatureAlgorithm;
import java.io.FileReader;
import java.security.KeyPair;
import java.util.Properties;

public class Main {
    public static void main(String[] args) throws Exception {
        Properties props = new Properties();
        props.load(new FileReader("jwt.properties"));
        SignatureAlgorithm alg = (SignatureAlgorithm) Jwts.SIG.get().forKey(props.getProperty("jwt.signing-alg"));
        KeyPair pair = alg.keyPair().build();
        System.out.println(Jwts.builder().subject(args[0]).signWith(pair.getPrivate(), alg).compact());
    }
}
