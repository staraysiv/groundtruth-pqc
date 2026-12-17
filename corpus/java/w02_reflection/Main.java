package w02_reflection;

import java.lang.reflect.Method;

public class Main {
    public static void main(String[] args) throws Exception {
        Class<?> cls = Class.forName("javax.crypto." + "Cipher");
        Method factory = cls.getMethod("getInstance", String.class);
        Object cipher = factory.invoke(null, "RC4");
        System.out.println(cipher.getClass().getSimpleName());
    }
}
