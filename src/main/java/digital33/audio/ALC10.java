package digital33.audio;
import java.nio.*;
import org.teavm.interop.*;
import org.teavm.interop.c.Include;
@Include("openal_bridge.h")
public final class ALC10 {
 @Import(name="d33_alc_open") private static native long open(Address name);
 @Import(name="d33_alc_close") private static native int close(long dev);
 @Import(name="d33_alc_context") private static native long context(long dev,Address attrs);
 @Import(name="d33_alc_destroy") public static native void alcDestroyContext(long context);
 @Import(name="d33_alc_current") private static native int current(long context);
 @Import(name="d33_alc_error") public static native int alcGetError(long device);
 @Import(name="d33_alc_integer") public static native int alcGetInteger(long device,int param);
 @Import(name="d33_alc_string") static native Address string(long device,int param);
 @Import(name="d33_alc_extension") private static native int extension(long dev,Address name);
 public static long alcOpenDevice(CharSequence name){return open(name==null?Address.fromInt(0):Address.ofData(ALStrings.utf8(name)));}
 public static long alcOpenDevice(ByteBuffer name){if(name==null)return open(Address.fromInt(0));byte[] a=new byte[name.remaining()+1];name.duplicate().get(a,0,a.length-1);return open(Address.ofData(a));}
 public static boolean alcCloseDevice(long device){return close(device)!=0;}
 public static boolean alcMakeContextCurrent(long ctx){return current(ctx)!=0;}
 public static long alcCreateContext(long device,IntBuffer attrs){if(attrs==null)return context(device,Address.fromInt(0));int[] a=new int[attrs.remaining()+1];attrs.duplicate().get(a,0,a.length-1);return context(device,Address.ofData(a));}
 public static String alcGetString(long device,int param){return ALStrings.one(string(device,param));}
 static boolean hasExtension(long device,String name){return extension(device,Address.ofData(ALStrings.utf8(name)))!=0;}
}