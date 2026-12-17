package w07_field_constructor;

import java.security.MessageDigest;

public class Main {
    public static void main(String[] args) throws Exception {
        Hasher hasher = new Hasher("SHA-1");
        System.out.println(hasher.hash(args[0]).length);
    }
}

class Hasher {
    private final String algorithm;

    Hasher(String algorithm) {
        this.algorithm = algorithm;
    }

    byte[] hash(String text) throws Exception {
        return MessageDigest.getInstance(algorithm).digest(text.getBytes());
    }
}
