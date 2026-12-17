package d09_sha256;

import java.security.MessageDigest;

public class Main {
    public static void main(String[] args) throws Exception {
        byte[] d = MessageDigest.getInstance("SHA-256").digest(args[0].getBytes());
        System.out.println(d.length);
    }
}
