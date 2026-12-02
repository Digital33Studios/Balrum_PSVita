package digital33.gl;
public final class GL {
 public static GLCapabilities createCapabilities(){
  if(FixedGL.glGetString(7937)==null)throw new IllegalStateException("No Vita GL context");
  return new GLCapabilities();
 }
}
