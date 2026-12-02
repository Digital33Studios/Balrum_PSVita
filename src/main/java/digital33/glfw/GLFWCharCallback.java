package digital33.glfw;
public final class GLFWCharCallback implements GLFWCharCallbackI {
 private GLFWCharCallbackI callback;
 public GLFWCharCallback(GLFWCharCallbackI callback){this.callback=callback;}
 public void invoke(long w,int codepoint){if(callback!=null)callback.invoke(w,codepoint);}
 public void free(){callback=null;}
}
