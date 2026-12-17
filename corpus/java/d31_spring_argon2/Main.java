package d31_spring_argon2;

import org.springframework.security.crypto.argon2.Argon2PasswordEncoder;

public class Main {
    public static void main(String[] args) throws Exception {
        Argon2PasswordEncoder encoder = Argon2PasswordEncoder.defaultsForSpringSecurity_v5_8();
        System.out.println(encoder.encode(args[0]));
    }
}
