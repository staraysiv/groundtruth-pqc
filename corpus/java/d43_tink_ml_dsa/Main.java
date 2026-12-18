package d43_tink_ml_dsa;

import com.google.crypto.tink.KeysetHandle;
import com.google.crypto.tink.PublicKeySign;
import com.google.crypto.tink.signature.MlDsaParameters;
import com.google.crypto.tink.signature.MlDsaSignKeyManager;

public class Main {
    public static void main(String[] args) throws Exception {
        MlDsaSignKeyManager.registerPair();
        KeysetHandle handle = KeysetHandle.generateNew(
                MlDsaParameters.create(MlDsaParameters.MlDsaInstance.ML_DSA_65, MlDsaParameters.Variant.TINK));
        PublicKeySign signer = handle.getPrimitive(PublicKeySign.class);
        System.out.println(signer.sign("firmware image".getBytes()).length);
    }
}
