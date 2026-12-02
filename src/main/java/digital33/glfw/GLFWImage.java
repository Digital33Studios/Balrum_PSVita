package digital33.glfw;
import java.nio.ByteBuffer;
public final class GLFWImage {
 public static Buffer malloc(int n,MemoryStack stack){if(n!=1)throw new IllegalArgumentException("single icon");return new Buffer();}
 public static final class Buffer {
  int w,h;ByteBuffer data;
  public Buffer width(int x){w=x;return this;}
  public Buffer height(int x){h=x;return this;}
  public Buffer pixels(ByteBuffer x){data=x;return this;}
 }
}
