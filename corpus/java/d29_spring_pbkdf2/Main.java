package d29_spring_pbkdf2;

import org.springframework.security.crypto.password.Pbkdf2PasswordEncoder;
import org.springframework.security.crypto.password.Pbkdf2PasswordEncoder.SecretKeyFactoryAlgorithm;

public class Main {
    public static void main(String[] args) throws Exception {
        Pbkdf2PasswordEncoder encoder = new Pbkdf2PasswordEncoder("", 16, 310000, SecretKeyFactoryAlgorithm.PBKDF2WithHmacSHA256);
        System.out.println(encoder.encode(args[0]));
    }
}
