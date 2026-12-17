package w04_helper_class;

public class Main {
    public static void main(String[] args) throws Exception {
        System.out.println(Seal.seal(args[0].getBytes(), new byte[12]).length);
    }
}
