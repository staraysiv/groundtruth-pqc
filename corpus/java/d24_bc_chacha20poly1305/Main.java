package d24_bc_chacha20poly1305;

import org.bouncycastle.crypto.modes.ChaCha20Poly1305;
import org.bouncycastle.crypto.params.AEADParameters;
import org.bouncycastle.crypto.params.KeyParameter;

public class Main {
    public static void main(String[] args) throws Exception {
        ChaCha20Poly1305 aead = new ChaCha20Poly1305();
        aead.init(true, new AEADParameters(new KeyParameter(new byte[32]), 128, new byte[12]));
        byte[] in = args[0].getBytes(), out = new byte[aead.getOutputSize(in.length)];
        int n = aead.processBytes(in, 0, in.length, out, 0);
        System.out.println(n + aead.doFinal(out, n));
    }
}
