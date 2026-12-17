package a03_fully_qualified;

public class Main {
    public static void main(String[] args) throws Exception {
        var kpg = java.security.KeyPairGenerator.getInstance("DSA");
        kpg.initialize(2048);
        System.out.println(kpg.generateKeyPair().getPublic().getFormat());
    }
}
