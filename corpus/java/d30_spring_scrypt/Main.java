package d30_spring_scrypt;

import org.springframework.security.crypto.scrypt.SCryptPasswordEncoder;

public class Main {
    public static void main(String[] args) throws Exception {
        SCryptPasswordEncoder encoder = SCryptPasswordEncoder.defaultsForSpringSecurity_v5_8();
        System.out.println(encoder.encode(args[0]));
    }
}
