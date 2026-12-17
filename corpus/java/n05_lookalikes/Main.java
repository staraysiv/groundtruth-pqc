package n05_lookalikes;

import java.util.Base64;
import java.util.Random;
import java.util.UUID;
import java.util.zip.CRC32;

public class Main {
    public static void main(String[] args) {
        CRC32 crc = new CRC32();
        crc.update(args[0].getBytes());
        String id = UUID.randomUUID().toString();
        String b64 = Base64.getEncoder().encodeToString(args[0].getBytes());
        System.out.println(crc.getValue() + id + b64 + new Random().nextInt());
    }
}
