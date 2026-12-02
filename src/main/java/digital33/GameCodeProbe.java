package digital33;
import balconytools.FastQSort_Integers;
import java.util.Arrays;
public final class GameCodeProbe {
    public static void main(String[] args) {
        int[] values = {42, -12, 7, 0, 19, 7, 1, -1, 42, 2};
        int[] expected = {-12, -1, 0, 1, 2, 7, 7, 19, 42, 42};
        FastQSort_Integers.sort(values);
        if (!Arrays.equals(values, expected)) throw new AssertionError(Arrays.toString(values));
        System.out.println("Balrum original FastQSort: " + Arrays.toString(values));
    }
}
