package d42_sha3;

import java.security.MessageDigest;

public class Main {
    public static void main(String[] args) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA3-256");
        System.out.println(md.digest(args[0].getBytes()).length);
    }
}
