package digital33.glfw;
import org.teavm.interop.*;
import org.teavm.interop.c.Include;
@Include("vita_window.h")
public final class GLFW {
 private static boolean initialized,context,window,close,vsync=true;
 private static int lastButtons,mouseMask;
 private static double x=480,y=272;
 private static final int[] sample=new int[6];
 private static GLFWKeyCallback key;private static GLFWCharCallback character;
 private static GLFWCursorPosCallback cursor;private static GLFWScrollCallback scroll;
 private static GLFWMouseButtonCallback mouse;private static GLFWErrorCallback error;
 @Import(name="d33_window_init") private static native int initNative();
 @Import(name="d33_window_context") private static native int contextNative();
 @Import(name="d33_window_present") private static native void presentNative(int vsync);
 @Import(name="d33_window_poll") private static native int pollNative(Address output);
 private static void check(long w){if(w!=1||!window)throw new IllegalStateException("invalid Vita window");}
 public static boolean glfwInit(){if(!initialized)initialized=initNative()==0;return initialized;}
 public static void glfwDefaultWindowHints(){}
 public static void glfwWindowHint(int hint,int value){} // Fixed native display/context.
 public static long glfwCreateWindow(int w,int h,CharSequence title,long monitor,long share){
  if(!initialized||w<=0||h<=0||share!=0||window)return 0;window=true;close=false;return 1;
 }
 public static void glfwMakeContextCurrent(long w){check(w);if(!context){if(contextNative()!=0)throw new IllegalStateException("vitaGL initialization");context=true;}}
 public static void glfwDestroyWindow(long w){check(w);freeCallbacks(w);window=false;}
 public static void glfwTerminate(){if(window)glfwDestroyWindow(1);initialized=false;close=false;}
 public static long glfwGetPrimaryMonitor(){return 1;}
 public static PointerBuffer glfwGetMonitors(){return new PointerBuffer(1);}
 public static String glfwGetMonitorName(long m){return m==1?"PS Vita LCD":null;}
 public static GLFWVidMode glfwGetVideoMode(long m){return m==1?new GLFWVidMode():null;}
 public static GLFWVidMode.Buffer glfwGetVideoModes(long m){return m==1?new GLFWVidMode.Buffer():null;}
 public static String glfwGetVersionString(){return "Digital33 Vita GLFW compatibility";}
 public static void glfwGetFramebufferSize(long w,int[] width,int[] height){check(w);width[0]=960;height[0]=544;}
 public static void glfwSetWindowMonitor(long w,long m,int x,int y,int width,int height,int refresh){check(w);}
 public static void glfwSetWindowPos(long w,int x,int y){check(w);}
 public static void glfwSetWindowSizeLimits(long w,int a,int b,int c,int d){check(w);}
 public static void glfwShowWindow(long w){check(w);}
 public static void glfwFocusWindow(long w){check(w);}
 public static void glfwSetWindowIcon(long w,GLFWImage.Buffer icon){check(w);} // Vita LiveArea icon is packaged separately.
 public static void glfwSetInputMode(long w,int mode,int value){check(w);}
 public static void glfwSetWindowShouldClose(long w,boolean v){check(w);close=v;}
 public static boolean glfwWindowShouldClose(long w){check(w);return close;}
 public static void glfwSwapInterval(int i){vsync=i!=0;}
 public static void glfwSwapBuffers(long w){check(w);if(!context)throw new IllegalStateException("no GL context");presentNative(vsync?1:0);}
 public static int glfwGetKeyScancode(int k){return k>=32&&k<=348?k:-1;}
 public static String glfwGetKeyName(int k,int scan){
  int v=k<0?scan:k;
  if(v>=65&&v<=90)return Character.toString((char)(v+32));
  if(v>=32&&v<=126)return Character.toString((char)v);
  return null;
 }
 public static int glfwGetMouseButton(long w,int button){check(w);return button>=0&&button<3?(mouseMask>>button)&1:0;}
 public static void glfwSetCursorPos(long w,double xx,double yy){check(w);move(xx,yy);}
 private static void move(double xx,double yy){
  xx=Math.max(0,Math.min(959,xx));yy=Math.max(0,Math.min(543,yy));
  if(xx!=x||yy!=y){x=xx;y=yy;if(cursor!=null)cursor.invoke(1,x,y);}
 }
 private static void keyEdge(int old,int now,int mask,int code){
  if(((old^now)&mask)!=0&&key!=null)key.invoke(1,code,code,(now&mask)!=0?1:0,0);
 }
 // Vita button masks, provisional bindings pending gameplay feedback.
 public static void dispatchSample(int buttons,int lx,int ly,int touch,int tx,int ty){
  if(!window)return;
  if(touch!=0)move(tx,ty);
  else {
   int dx=lx-128,dy=ly-128;
   if(Math.abs(dx)>20||Math.abs(dy)>20)move(x+(Math.abs(dx)>20?dx/18.0:0),y+(Math.abs(dy)>20?dy/18.0:0));
  }
  // Match Balrum's original default movement bindings (W/D/S/A).
  keyEdge(lastButtons,buttons,0x10,87);keyEdge(lastButtons,buttons,0x20,68);
  keyEdge(lastButtons,buttons,0x40,83);keyEdge(lastButtons,buttons,0x80,65);
  keyEdge(lastButtons,buttons,0x1000,256);keyEdge(lastButtons,buttons,0x8,257);keyEdge(lastButtons,buttons,1,258);
  int next=((buttons&0x4000)!=0||touch!=0?1:0)|((buttons&0x2000)!=0?2:0)|((buttons&0x8000)!=0?4:0);
  int previous=mouseMask;mouseMask=next;
  for(int i=0;i<3;i++)if(((previous^next)&(1<<i))!=0&&mouse!=null)mouse.invoke(1,i,(next>>i)&1,0);
  int rising=buttons&~lastButtons;
  if(scroll!=null){if((rising&0x100)!=0)scroll.invoke(1,0,-1);if((rising&0x200)!=0)scroll.invoke(1,0,1);}
  lastButtons=buttons;
 }
 public static void glfwPollEvents(){
  if(!window)return;
  if(pollNative(Address.ofData(sample))==0)dispatchSample(sample[0],sample[1],sample[2],sample[3],sample[4],sample[5]);
 }
 public static GLFWKeyCallback glfwSetKeyCallback(long w,GLFWKeyCallbackI cb){check(w);GLFWKeyCallback old=key;key=cb==null?null:new GLFWKeyCallback(cb);return old;}
 public static GLFWCharCallback glfwSetCharCallback(long w,GLFWCharCallbackI cb){check(w);GLFWCharCallback old=character;character=cb==null?null:new GLFWCharCallback(cb);return old;}
 public static GLFWCursorPosCallback glfwSetCursorPosCallback(long w,GLFWCursorPosCallbackI cb){check(w);GLFWCursorPosCallback old=cursor;cursor=cb==null?null:new GLFWCursorPosCallback(cb);return old;}
 public static GLFWScrollCallback glfwSetScrollCallback(long w,GLFWScrollCallbackI cb){check(w);GLFWScrollCallback old=scroll;scroll=cb==null?null:new GLFWScrollCallback(cb);return old;}
 public static GLFWMouseButtonCallback glfwSetMouseButtonCallback(long w,GLFWMouseButtonCallbackI cb){check(w);GLFWMouseButtonCallback old=mouse;mouse=cb==null?null:new GLFWMouseButtonCallback(cb);return old;}
 public static GLFWErrorCallback glfwSetErrorCallback(GLFWErrorCallbackI cb){GLFWErrorCallback old=error;error=cb==null?null:new GLFWErrorCallback(cb);return old;}
 public static void freeCallbacks(long w){check(w);key=null;character=null;cursor=null;scroll=null;mouse=null;lastButtons=0;mouseMask=0;}
}
