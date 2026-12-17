package n03_misleading_names;

public class Main {
    static final String md5Label = "checksum";
    static final String sha1Column = "legacy_id";

    static final class DesConfig {
        static final boolean ENABLED = false;
    }

    static boolean rsaReady() {
        return false;
    }

    public static void main(String[] args) {
        System.out.println(md5Label + sha1Column + DesConfig.ENABLED + rsaReady());
    }
}
