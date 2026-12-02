package digital33.gl;
import java.nio.*;
import org.teavm.interop.*;
import org.teavm.interop.c.Include;
@Include("fixed_gl.h")
public final class FixedGL {
    @Import(name="d33_fixed_glDisableClientState") public static native void glDisableClientState(int a0);
    @Import(name="d33_fixed_glEnableClientState") public static native void glEnableClientState(int a0);
    @Import(name="d33_fixed_glLoadIdentity") public static native void glLoadIdentity();
    @Import(name="d33_fixed_glMatrixMode") public static native void glMatrixMode(int a0);
    @Import(name="d33_fixed_glOrtho") public static native void glOrtho(double a0,double a1,double a2,double a3,double a4,double a5);
    @Import(name="d33_fixed_glTexEnvi") public static native void glTexEnvi(int a0,int a1,int a2);
    @Import(name="d33_fixed_glTranslatef") public static native void glTranslatef(float a0,float a1,float a2);
    @Import(name="d33_fixed_glBindTexture") public static native void glBindTexture(int a0,int a1);
    @Import(name="d33_fixed_glBlendFunc") public static native void glBlendFunc(int a0,int a1);
    @Import(name="d33_fixed_glClear") public static native void glClear(int a0);
    @Import(name="d33_fixed_glClearColor") public static native void glClearColor(float a0,float a1,float a2,float a3);
    @Import(name="d33_fixed_glDepthMask") public static native void glDepthMask(boolean a0);
    @Import(name="d33_fixed_glDisable") public static native void glDisable(int a0);
    @Import(name="d33_fixed_glEnable") public static native void glEnable(int a0);
    @Import(name="d33_fixed_glFinish") public static native void glFinish();
    @Import(name="d33_fixed_glFlush") public static native void glFlush();
    @Import(name="d33_fixed_glGetError") public static native int glGetError();
    @Import(name="d33_fixed_glReadBuffer") public static native void glReadBuffer(int a0);
    @Import(name="d33_fixed_glTexParameteri") public static native void glTexParameteri(int a0,int a1,int a2);
    @Import(name="d33_fixed_glViewport") public static native void glViewport(int a0,int a1,int a2,int a3);
    @Import(name="d33_fixed_glActiveTexture") public static native void glActiveTexture(int a0);
    @Import(name="d33_fixed_glBlendFuncSeparate") public static native void glBlendFuncSeparate(int a0,int a1,int a2,int a3);
    @Import(name="d33_fixed_gen_texture") public static native int glGenTextures();
    @Import(name="d33_fixed_delete_texture") public static native void glDeleteTextures(int texture);
    @Import(name="d33_fixed_get_int") public static native int glGetInteger(int name);
    @Import(name="d33_fixed_get_string") private static native Address getString(int name);
    public static String glGetString(int name){
        Address a=getString(name);if(a.toLong()==0)return null;
        StringBuilder s=new StringBuilder();for(int i=0;i<4096;i++){int b=a.add(i).getByte()&255;if(b==0)return s.toString();s.append((char)b);}
        throw new IllegalStateException("GL string too long");
    }
    @Import(name="d33_fixed_pointer") private static native int pointer(int slot,int size,int type,int stride,Address a,int n);
    @Import(name="d33_fixed_draw") private static native int draw(int mode,int first,int count);
    private static void upload(int slot,int size,int type,int stride,FloatBuffer source){
        // The Vita C build adds a guarded native-order FloatBuffer fast path.
        // This portable fallback also supports byte-swapped and unknown views.
        if(source==null)throw new NullPointerException("vertex data");
        float[] data=new float[source.remaining()];source.duplicate().get(data);
        int result=pointer(slot,size,type,stride,Address.ofData(data),data.length);
        if(result!=0)throw new IllegalStateException("client array "+result);
    }
    public static void glVertexPointer(int size,int type,int stride,FloatBuffer b){upload(0,size,type,stride,b);}
    public static void glColorPointer(int size,int type,int stride,FloatBuffer b){upload(1,size,type,stride,b);}
    public static void glTexCoordPointer(int size,int type,int stride,FloatBuffer b){upload(2,size,type,stride,b);}
    public static void glDrawArrays(int mode,int first,int count){int e=draw(mode,first,count);if(e!=0)throw new IllegalStateException("draw bounds "+e);}
    @Import(name="d33_fixed_tex_image") private static native void image(int target,int level,int internal,int w,int h,int border,int format,int type,Address p);
    @Import(name="d33_fixed_tex_sub") private static native void sub(int target,int level,int x,int y,int w,int h,int format,int type,Address p);
    private static byte[] pixels(ByteBuffer b,int w,int h,int format,int type){
        if(w<0||h<0||type!=5121)throw new IllegalArgumentException("texture dimensions/type");
        int channels=format==6408||format==32993?4:format==6407?3:format==6406||format==6409?1:format==6410?2:0;
        if(channels==0)throw new IllegalArgumentException("texture format "+format);
        long row=(long)w*channels;
        long needed=h==0?0:((row+3)&~3L)*(h-1)+row;
        if(needed>b.remaining())throw new IllegalArgumentException("short texture buffer "+b.remaining()+"/"+needed);
        byte[] data=new byte[b.remaining()];b.duplicate().get(data);return data;
    }
    public static void glTexImage2D(int target,int level,int internal,int w,int h,int border,int format,int type,ByteBuffer b){
        byte[] data=b==null?null:pixels(b,w,h,format,type);
        image(target,level,internal,w,h,border,format,type,data==null?Address.fromInt(0):Address.ofData(data));
    }
    public static void glTexSubImage2D(int target,int level,int x,int y,int w,int h,int format,int type,ByteBuffer b){
        byte[] data=pixels(b,w,h,format,type);
        sub(target,level,x,y,w,h,format,type,Address.ofData(data));
    }
}
