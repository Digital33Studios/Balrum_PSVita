import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
public final class PatchGameWindow {
 public static void main(String[] args)throws Exception{
  Path src=Paths.get(args[0]),dst=Paths.get(args[1]);if(Files.exists(dst))throw new IOException("Refusing overwrite");
  Set<String> names=new HashSet<>(Arrays.asList("GLFW","GLFWVidMode","GLFWVidMode$Buffer","GLFWImage","GLFWImage$Buffer","Callbacks"));
  for(String n:new String[]{"Key","Char","CursorPos","Scroll","MouseButton","Error"}){names.add("GLFW"+n+"Callback");names.add("GLFW"+n+"CallbackI");}
  int changed=0;
  try(JarFile in=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
   Enumeration<JarEntry> entries=in.entries();
   while(entries.hasMoreElements()){
    JarEntry e=entries.nextElement();String n=e.getName();byte[] bytes;try(InputStream s=in.getInputStream(e)){bytes=s.readAllBytes();}
    if(n.endsWith(".class")&&!n.startsWith("org/")&&!n.startsWith("com/codedisaster/")&&!n.startsWith("META-INF/")){
     boolean[] touched={false};ClassWriter w=new ClassWriter(0);
     Remapper mapper=new Remapper(Opcodes.ASM9){
      public String map(String type){
       if(type.startsWith("org/lwjgl/glfw/")&&names.contains(type.substring("org/lwjgl/glfw/".length()))){touched[0]=true;return "digital33/glfw/"+type.substring("org/lwjgl/glfw/".length());}
       if(type.equals("org/lwjgl/PointerBuffer")){touched[0]=true;return "digital33/glfw/PointerBuffer";}
       if(type.equals("org/lwjgl/system/MemoryStack")){touched[0]=true;return "digital33/glfw/MemoryStack";}
       return type;
      }
     };
     ClassRemapper remap=new ClassRemapper(w,mapper);
     new ClassReader(bytes).accept(new ClassVisitor(Opcodes.ASM9,remap){
      public MethodVisitor visitMethod(int a,String name,String d,String sig,String[] ex){
       return new MethodVisitor(Opcodes.ASM9,super.visitMethod(a,name,d,sig,ex)){
        public void visitMethodInsn(int op,String owner,String method,String desc,boolean itf){
         if(owner.equals("org/lwjgl/glfw/GLFWVidMode$Buffer")&&method.equals("get")&&desc.equals("(I)Lorg/lwjgl/system/Struct;"))desc="(I)Lorg/lwjgl/glfw/GLFWVidMode;";
         super.visitMethodInsn(op,owner,method,desc,itf);
        }
       };
      }
     },0);
     if(touched[0]){bytes=w.toByteArray();changed++;System.out.println(n);}
    }
    ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(bytes);out.closeEntry();
   }
  }
  System.out.println("Classes patched: "+changed);
 }
}
