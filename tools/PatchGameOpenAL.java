import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
public final class PatchGameOpenAL {
 public static void main(String[] args)throws Exception{
  Path src=Paths.get(args[0]),dst=Paths.get(args[1]);if(Files.exists(dst))throw new IOException("Refusing overwrite");
  Set<String> types=new HashSet<>(Arrays.asList("AL","ALC","AL10","ALC10","ALCapabilities","ALCCapabilities","ALUtil"));
  int changes=0;
  try(JarFile jar=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
   Enumeration<JarEntry> entries=jar.entries();while(entries.hasMoreElements()){
    JarEntry e=entries.nextElement();String n=e.getName();byte[] bytes;try(InputStream in=jar.getInputStream(e)){bytes=in.readAllBytes();}
    if(n.endsWith(".class")&&!n.startsWith("org/")&&!n.startsWith("com/codedisaster/")&&!n.startsWith("META-INF/")){
     boolean[] touched={false};ClassWriter w=new ClassWriter(0);
     new ClassReader(bytes).accept(new ClassRemapper(w,new Remapper(Opcodes.ASM9){
      public String map(String t){
       String leaf=t.substring(t.lastIndexOf('/')+1);
       if(t.startsWith("org/lwjgl/openal/")&&types.contains(leaf)){touched[0]=true;return "digital33/audio/"+leaf;}
       return t;
      }
     }),0);
     if(touched[0]){bytes=w.toByteArray();changes++;System.out.println(n);}
    }
    ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(bytes);out.closeEntry();
   }
  }
  System.out.println("Classes="+changes);
 }
}
