package digital33.glfw;
public final class GLFWMouseButtonCallback implements GLFWMouseButtonCallbackI {
 private GLFWMouseButtonCallbackI callback;
 public GLFWMouseButtonCallback(GLFWMouseButtonCallbackI callback){this.callback=callback;}
 public void invoke(long w,int button,int action,int mods){if(callback!=null)callback.invoke(w,button,action,mods);}
 public void free(){callback=null;}
}
