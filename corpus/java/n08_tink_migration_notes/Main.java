package n08_tink_migration_notes;

import java.util.Map;

public class Main {
    // Rollout notes only: which Tink key types each team will adopt.
    static final Map<String, String> PLAN = Map.of(
            "signing", "ML_DSA_65 with Variant.TINK, after the HSM upgrade",
            "storage", "AES256_GCM keysets, rotate yearly",
            "backups", "SLH-DSA-SHA2-128s for long-lived archives");

    public static void main(String[] args) {
        String keysetHandle = "kms://projects/demo/keyRings/ring/cryptoKeys/key";
        PLAN.forEach((team, step) -> System.out.println(team + ": " + step));
        System.out.println(keysetHandle);
    }
}
