package a01_constant;

import java.security.MessageDigest;

public class Main {
    private static final String FINGERPRINT_ALG = "SHA-1";

    public static void main(String[] args) throws Exception {
        MessageDigest md = MessageDigest.getInstance(FINGERPRINT_ALG);
        System.out.println(md.digest(args[0].getBytes()).length);
    }
}
