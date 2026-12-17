package n02_log_string;

import java.util.logging.Logger;

public class Main {
    private static final Logger LOG = Logger.getLogger("audit");

    public static void main(String[] args) {
        LOG.info("rotation reminder: RSA keys expire next quarter");
        LOG.warning("upstream still reports MD5 checksums, ignoring them");
        System.out.println("TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256 disabled by policy");
    }
}
