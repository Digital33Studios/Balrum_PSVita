package digital33;
import java.nio.FloatBuffer;
public final class BatchState {
    public static int draws, drawCalls;
    public static FloatBuffer verBuff=FloatBuffer.allocate(128);
    public static FloatBuffer colBuff=FloatBuffer.allocate(256);
    public static FloatBuffer texBuff=FloatBuffer.allocate(128);
}
