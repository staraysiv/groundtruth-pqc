package n04_javadoc;

/**
 * Stores invoices.
 *
 * <p>Encryption at rest is handled by the database (AES-256), not by this service.
 * Signatures use the platform's ECDSA keys; this class never touches them.
 */
public class Main {
    /** Returns the invoice count. Not a SHA-256 hash, despite the field name in the old API. */
    static int count(String[] ids) {
        return ids.length;
    }

    public static void main(String[] args) {
        System.out.println(count(args));
    }
}
