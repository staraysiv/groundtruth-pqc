package d10_hmac;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

public class Main {
    public static void main(String[] args) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(args[0].getBytes(), mac.getAlgorithm()));
        System.out.println(mac.doFinal(args[1].getBytes()).length);
    }
}
