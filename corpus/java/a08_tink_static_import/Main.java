package a08_tink_static_import;

import static com.google.crypto.tink.signature.MlDsaParameters.MlDsaInstance.ML_DSA_87;

import com.google.crypto.tink.KeysetHandle;
import com.google.crypto.tink.PublicKeySign;
import com.google.crypto.tink.signature.MlDsaParameters;
import com.google.crypto.tink.signature.MlDsaSignKeyManager;

public class Main {
    public static void main(String[] args) throws Exception {
        MlDsaSignKeyManager.registerPair();
        var params = MlDsaParameters.create(ML_DSA_87, MlDsaParameters.Variant.NO_PREFIX);
        PublicKeySign signer = KeysetHandle.generateNew(params).getPrimitive(PublicKeySign.class);
        System.out.println(signer.sign(args[0].getBytes()).length);
    }
}
