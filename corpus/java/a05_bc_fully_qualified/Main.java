package a05_bc_fully_qualified;

import org.bouncycastle.crypto.params.KeyParameter;

public class Main {
    public static void main(String[] args) throws Exception {
        var stream = new org.bouncycastle.crypto.engines.RC4Engine();
        stream.init(true, new KeyParameter(new byte[16]));
        byte[] in = args[0].getBytes(), out = new byte[in.length];
        stream.processBytes(in, 0, in.length, out, 0);
        System.out.println(out.length);
    }
}
