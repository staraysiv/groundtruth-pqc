package a07_instance_field_literal;

import java.security.MessageDigest;

public class Main {
    private final String checksumAlgorithm = "MD5";

    byte[] checksum(byte[] data) throws Exception {
        return MessageDigest.getInstance(checksumAlgorithm).digest(data);
    }

    public static void main(String[] args) throws Exception {
        System.out.println(new Main().checksum(args[0].getBytes()).length);
    }
}
