package digital33.gl;
import java.nio.*;
public final class VitaBuffers {
    public static ByteBuffer createByteBuffer(int bytes){return ByteBuffer.allocateDirect(bytes).order(ByteOrder.nativeOrder());}
    public static FloatBuffer createFloatBuffer(int count){return createByteBuffer(Math.multiplyExact(count,4)).asFloatBuffer();}
    public static ByteBuffer memAlloc(int bytes){return createByteBuffer(bytes);}
}
