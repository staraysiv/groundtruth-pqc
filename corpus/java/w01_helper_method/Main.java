package w01_helper_method;

import java.security.MessageDigest;

public class Main {
    static byte[] digest(String alg, byte[] data) throws Exception {
        return MessageDigest.getInstance(alg).digest(data);
    }

    public static void main(String[] args) throws Exception {
        System.out.println(digest("MD5", args[0].getBytes()).length);
    }
}
