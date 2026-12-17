package d27_bc_desede;

import org.bouncycastle.crypto.BlockCipher;
import org.bouncycastle.crypto.engines.DESedeEngine;
import org.bouncycastle.crypto.params.KeyParameter;

public class Main {
    public static void main(String[] args) throws Exception {
        BlockCipher cipher = new DESedeEngine();
        cipher.init(true, new KeyParameter(new byte[24]));
        byte[] out = new byte[cipher.getBlockSize()];
        cipher.processBlock(new byte[8], 0, out, 0);
        System.out.println(out.length);
    }
}
