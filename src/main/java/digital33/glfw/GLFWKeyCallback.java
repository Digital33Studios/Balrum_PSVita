package digital33.glfw;
public final class GLFWKeyCallback implements GLFWKeyCallbackI {
 private GLFWKeyCallbackI callback;
 public GLFWKeyCallback(GLFWKeyCallbackI callback){this.callback=callback;}
 public void invoke(long w,int key,int scan,int action,int mods){if(callback!=null)callback.invoke(w,key,scan,action,mods);}
 public void free(){callback=null;}
}
