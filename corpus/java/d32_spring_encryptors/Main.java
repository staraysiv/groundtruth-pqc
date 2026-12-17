package d32_spring_encryptors;

import org.springframework.security.crypto.encrypt.BytesEncryptor;
import org.springframework.security.crypto.encrypt.Encryptors;
import org.springframework.security.crypto.keygen.KeyGenerators;

public class Main {
    public static void main(String[] args) throws Exception {
        String salt = KeyGenerators.string().generateKey();
        BytesEncryptor encryptor = Encryptors.stronger(args[0], salt);
        System.out.println(encryptor.encrypt(args[1].getBytes()).length);
    }
}
