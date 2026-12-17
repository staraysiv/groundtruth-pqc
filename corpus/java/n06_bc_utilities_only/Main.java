package n06_bc_utilities_only;

import org.bouncycastle.util.Arrays;
import org.bouncycastle.util.encoders.Base64;
import org.bouncycastle.util.encoders.Hex;

public class Main {
    public static void main(String[] args) throws Exception {
        // Bouncy Castle on the classpath, but only its encoders and array helpers: no crypto.
        byte[] raw = args[0].getBytes();
        String hex = Hex.toHexString(raw);
        String b64 = Base64.toBase64String(raw);
        System.out.println(hex + b64 + Arrays.areEqual(raw, Hex.decode(hex)));
    }
}
