package digital33.glfw;
public final class GLFWCursorPosCallback implements GLFWCursorPosCallbackI {
 private GLFWCursorPosCallbackI callback;
 public GLFWCursorPosCallback(GLFWCursorPosCallbackI callback){this.callback=callback;}
 public void invoke(long w,double x,double y){if(callback!=null)callback.invoke(w,x,y);}
 public void free(){callback=null;}
}
