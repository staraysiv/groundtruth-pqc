package d17_bc_sha256;

import org.bouncycastle.crypto.digests.SHA256Digest;

public class Main {
    public static void main(String[] args) throws Exception {
        SHA256Digest d = new SHA256Digest();
        byte[] in = args[0].getBytes(), out = new byte[d.getDigestSize()];
        d.update(in, 0, in.length);
        d.doFinal(out, 0);
        System.out.println(out.length);
    }
}
