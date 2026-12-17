package w03_dispatch_enum;

import java.security.MessageDigest;

public class Main {
    enum Profile {
        LEGACY("MD5"),
        MODERN("SHA-256");

        final String alg;

        Profile(String alg) {
            this.alg = alg;
        }
    }

    public static void main(String[] args) throws Exception {
        Profile p = Profile.valueOf(args[0]);
        System.out.println(MessageDigest.getInstance(p.alg).digest(args[1].getBytes()).length);
    }
}
