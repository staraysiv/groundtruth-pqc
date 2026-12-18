package c05_env_mac;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

public class Main {
    public static void main(String[] args) throws Exception {
        String alg = System.getenv().getOrDefault("WEBHOOK_MAC", "HmacSHA384");
        Mac mac = Mac.getInstance(alg);
        mac.init(new SecretKeySpec(new byte[48], alg));
        System.out.println(mac.doFinal(args[0].getBytes()).length);
    }
}
