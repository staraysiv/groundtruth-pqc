package w04_helper_class;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.spec.IvParameterSpec;

final class Seal {
    private static final String TRANSFORM = "ChaCha20-Poly1305";

    static byte[] seal(byte[] data, byte[] nonce) throws Exception {
        var key = KeyGenerator.getInstance("ChaCha20").generateKey();
        Cipher c = Cipher.getInstance(TRANSFORM);
        c.init(Cipher.ENCRYPT_MODE, key, new IvParameterSpec(nonce));
        return c.doFinal(data);
    }
}
