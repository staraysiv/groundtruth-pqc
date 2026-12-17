package d23_bc_hmac_sha1;

import org.bouncycastle.crypto.digests.SHA1Digest;
import org.bouncycastle.crypto.macs.HMac;
import org.bouncycastle.crypto.params.KeyParameter;

public class Main {
    public static void main(String[] args) throws Exception {
        HMac mac = new HMac(new SHA1Digest());
        mac.init(new KeyParameter(args[0].getBytes()));
        byte[] in = args[1].getBytes(), out = new byte[mac.getMacSize()];
        mac.update(in, 0, in.length);
        mac.doFinal(out, 0);
        System.out.println(out.length);
    }
}
