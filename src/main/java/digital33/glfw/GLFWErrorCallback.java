package digital33.glfw;
public final class GLFWErrorCallback implements GLFWErrorCallbackI {
 private GLFWErrorCallbackI callback;
 public GLFWErrorCallback(GLFWErrorCallbackI callback){this.callback=callback;}
 public void invoke(int code,long description){if(callback!=null)callback.invoke(code,description);}
 public void free(){callback=null;}
}
