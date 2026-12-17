package n01_comment;

public class Main {
    // TODO: migrate the RSA-2048 signing keys to ML-DSA before 2030.
    // Old builds hashed passwords with MD5; that code was removed in 2021.
    public static void main(String[] args) {
        /* SHA-1 fingerprints are no longer accepted by the gateway. */
        System.out.println(args.length);
    }
}
