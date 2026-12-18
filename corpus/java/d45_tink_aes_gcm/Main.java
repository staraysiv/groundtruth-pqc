package d45_tink_aes_gcm;

import com.google.crypto.tink.Aead;
import com.google.crypto.tink.KeysetHandle;
import com.google.crypto.tink.aead.AeadConfig;
import com.google.crypto.tink.aead.PredefinedAeadParameters;

public class Main {
    public static void main(String[] args) throws Exception {
        AeadConfig.register();
        KeysetHandle handle = KeysetHandle.generateNew(PredefinedAeadParameters.AES256_GCM);
        Aead aead = handle.getPrimitive(Aead.class);
        System.out.println(aead.encrypt("customer record".getBytes(), "tenant-7".getBytes()).length);
    }
}
