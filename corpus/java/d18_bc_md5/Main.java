package d18_bc_md5;

import org.bouncycastle.crypto.digests.MD5Digest;

public class Main {
    public static void main(String[] args) throws Exception {
        MD5Digest d = new MD5Digest();
        byte[] in = args[0].getBytes(), out = new byte[d.getDigestSize()];
        d.update(in, 0, in.length);
        d.doFinal(out, 0);
        System.out.println(out.length);
    }
}
