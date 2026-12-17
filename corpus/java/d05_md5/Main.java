package d05_md5;

import java.security.MessageDigest;

public class Main {
    public static void main(String[] args) throws Exception {
        byte[] d = MessageDigest.getInstance("MD5").digest(args[0].getBytes());
        System.out.println(d.length);
    }
}
