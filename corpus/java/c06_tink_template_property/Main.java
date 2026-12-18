package c06_tink_template_property;

import com.google.crypto.tink.Aead;
import com.google.crypto.tink.KeyTemplates;
import com.google.crypto.tink.KeysetHandle;
import com.google.crypto.tink.aead.AeadConfig;
import java.io.FileReader;
import java.util.Properties;

public class Main {
    public static void main(String[] args) throws Exception {
        Properties p = new Properties();
        try (var r = new FileReader("tink.properties")) {
            p.load(r);
        }
        AeadConfig.register();
        String template = p.getProperty("aead.template");
        KeysetHandle handle = KeysetHandle.generateNew(KeyTemplates.get(template));
        Aead aead = handle.getPrimitive(Aead.class);
        System.out.println(aead.encrypt(args[0].getBytes(), new byte[0]).length);
    }
}
