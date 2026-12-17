package w05_bc_digest_factory;

import org.bouncycastle.crypto.Digest;
import org.bouncycastle.crypto.digests.SHA1Digest;
import org.bouncycastle.crypto.digests.SHA256Digest;

public class Main {
    public static void main(String[] args) throws Exception {
        Digest d = Digests.forProfile(args[0]);
        byte[] in = args[1].getBytes(), out = new byte[d.getDigestSize()];
        d.update(in, 0, in.length);
        d.doFinal(out, 0);
        System.out.println(out.length);
    }
}

final class Digests {
    static Digest forProfile(String profile) {
        return switch (profile) {
            case "legacy" -> new SHA1Digest();
            default -> new SHA256Digest();
        };
    }
}
