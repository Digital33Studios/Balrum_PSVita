package digital33.audio;
import java.nio.*;
import java.util.*;
import org.teavm.interop.*;
import org.teavm.interop.c.Include;
@Include("vorbis_bridge.h")
public final class VitaVorbis {
 @Import(name="d33_vorbis_open") private static native long open(Address data,int len,Address meta);
 @Import(name="d33_vorbis_read") private static native int read(long handle,int channels,Address data,int shorts);
 @Import(name="d33_vorbis_close") private static native void close(long handle);
 private static final Map<Long,int[]> streams=new HashMap<>();
 public static long stb_vorbis_open_memory(ByteBuffer b,IntBuffer err,VorbisAlloc allocation){
  if(allocation!=null)throw new UnsupportedOperationException("custom allocator");
  byte[] data=new byte[b.remaining()];b.duplicate().get(data);int[] meta=new int[4];
  long h=open(Address.ofData(data),data.length,Address.ofData(meta));
  if(err!=null)err.put(err.position(),meta[3]);
  if(h!=0)streams.put(h,meta);
  return h;
 }
 private static int[] metadata(long h){int[] m=streams.get(h);if(m==null)throw new IllegalArgumentException("closed Vorbis stream");return m;}
 public static VorbisInfo stb_vorbis_get_info(long h,VorbisInfo info){int[] m=metadata(h);info.channels=m[0];info.rate=m[1];return info;}
 public static int stb_vorbis_stream_length_in_samples(long h){return metadata(h)[2];}
 public static int stb_vorbis_get_samples_short_interleaved(long h,int channels,ShortBuffer dst){
  int[] m=metadata(h);if(channels!=m[0])throw new UnsupportedOperationException("channel conversion");
  ShortBuffer out=dst.duplicate();short[] scratch=new short[8192];int frames=0;
  while(out.remaining()>=channels){
   int shorts=Math.min(scratch.length,out.remaining());shorts-=shorts%channels;
   int n=read(h,channels,Address.ofData(scratch),shorts);
   if(n<0)throw new IllegalStateException("Vorbis decode "+n);
   if(n==0)break;out.put(scratch,0,n*channels);frames+=n;
  }
  return frames;
 }
 public static void stb_vorbis_close(long h){if(streams.remove(h)!=null)close(h);}
}
