package d06_sha1;

import java.security.MessageDigest;

public class Main {
    public static void main(String[] args) throws Exception {
        byte[] d = MessageDigest.getInstance("SHA-1").digest(args[0].getBytes());
        System.out.println(d.length);
    }
}
