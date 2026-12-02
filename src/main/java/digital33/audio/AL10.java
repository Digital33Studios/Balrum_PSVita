package digital33.audio;
import java.nio.*;
import org.teavm.interop.*;
import org.teavm.interop.c.Include;
@Include("openal_bridge.h")
public final class AL10 {
 @Import(name="d33_alDeleteBuffers") public static native void alDeleteBuffers(int a0);
 @Import(name="d33_alDeleteSources") public static native void alDeleteSources(int a0);
 @Import(name="d33_alGetError") public static native int alGetError();
 @Import(name="d33_alSourcePause") public static native void alSourcePause(int a0);
 @Import(name="d33_alSourcePlay") public static native void alSourcePlay(int a0);
 @Import(name="d33_alSourceStop") public static native void alSourceStop(int a0);
 @Import(name="d33_alSourcef") public static native void alSourcef(int a0,int a1,float a2);
 @Import(name="d33_alSourcei") public static native void alSourcei(int a0,int a1,int a2);
 @Import(name="d33_al_gen_buffers") public static native int alGenBuffers();
 @Import(name="d33_al_gen_sources") public static native int alGenSources();
 @Import(name="d33_al_get_source_i") public static native int alGetSourcei(int source,int param);
 @Import(name="d33_al_get_string") private static native Address string(int param);
 public static String alGetString(int param){return ALStrings.one(string(param));}
 @Import(name="d33_al_buffer") private static native void buffer(int id,int format,Address data,int count,int freq);
 public static void alBufferData(int id,int format,ByteBuffer b,int freq){byte[] a=new byte[b.remaining()];b.duplicate().get(a);buffer(id,format,Address.ofData(a),a.length,freq);}
 @Import(name="d33_al_listener") private static native void listener(int param,Address data);
 public static void alListenerfv(int param,float[] value){if(value.length<(param==0x100f?6:3))throw new IllegalArgumentException("listener data");listener(param,Address.ofData(value));}
 @Import(name="d33_al_source_fv") private static native void sourcefv(int source,int param,Address data);
 public static void alSourcefv(int source,int param,FloatBuffer value){if(value.remaining()<3)throw new IllegalArgumentException("source vector");float[] a=new float[3];value.duplicate().get(a);sourcefv(source,param,Address.ofData(a));}
 @Import(name="d33_al_queue") private static native void queue(int source,int n,Address ids);
 @Import(name="d33_al_unqueue") private static native void unqueue(int source,int n,Address ids);
 public static void alSourceQueueBuffers(int source,int id){int[] a={id};queue(source,1,Address.ofData(a));}
 public static void alSourceQueueBuffers(int source,IntBuffer ids){int[] a=new int[ids.remaining()];ids.duplicate().get(a);queue(source,a.length,Address.ofData(a));}
 public static void alSourceUnqueueBuffers(int source,IntBuffer ids){int[] a=new int[ids.remaining()];unqueue(source,a.length,Address.ofData(a));ids.duplicate().put(a);}
}
