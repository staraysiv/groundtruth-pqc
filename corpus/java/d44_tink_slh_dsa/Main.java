package d44_tink_slh_dsa;

import com.google.crypto.tink.KeysetHandle;
import com.google.crypto.tink.PublicKeySign;
import com.google.crypto.tink.signature.SlhDsaParameters;
import com.google.crypto.tink.signature.SlhDsaSignKeyManager;

public class Main {
    public static void main(String[] args) throws Exception {
        SlhDsaSignKeyManager.registerPair();
        KeysetHandle handle = KeysetHandle.generateNew(
                SlhDsaParameters.createSlhDsaWithSha2And128S(SlhDsaParameters.Variant.NO_PREFIX));
        PublicKeySign signer = handle.getPrimitive(PublicKeySign.class);
        System.out.println(signer.sign("release tag".getBytes()).length);
    }
}
