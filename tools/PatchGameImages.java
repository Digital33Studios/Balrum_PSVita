import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
public final class PatchGameImages {
 public static void main(String[] args)throws Exception{
  Path src=Paths.get(args[0]),dst=Paths.get(args[1]);if(Files.exists(dst))throw new IOException("Refusing overwrite");
  Set<String> allowed=new HashSet<>(Arrays.asList(
   "stbi_failure_reason()Ljava/lang/String;",
   "stbi_image_free(Ljava/nio/ByteBuffer;)V",
   "stbi_info_from_memory(Ljava/nio/ByteBuffer;Ljava/nio/IntBuffer;Ljava/nio/IntBuffer;Ljava/nio/IntBuffer;)Z",
   "stbi_load(Ljava/lang/CharSequence;Ljava/nio/IntBuffer;Ljava/nio/IntBuffer;Ljava/nio/IntBuffer;I)Ljava/nio/ByteBuffer;",
   "stbi_load_from_memory(Ljava/nio/ByteBuffer;Ljava/nio/IntBuffer;Ljava/nio/IntBuffer;Ljava/nio/IntBuffer;I)Ljava/nio/ByteBuffer;"));
  int classes=0,calls=0;
  try(JarFile jar=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
   Enumeration<JarEntry> entries=jar.entries();while(entries.hasMoreElements()){
    JarEntry e=entries.nextElement();String n=e.getName();byte[] bytes;try(InputStream in=jar.getInputStream(e)){bytes=in.readAllBytes();}
    if(n.endsWith(".class")&&!n.startsWith("org/")&&!n.startsWith("com/codedisaster/")&&!n.startsWith("META-INF/")){
     int[] count={0};ClassWriter w=new ClassWriter(0);
     new ClassReader(bytes).accept(new ClassVisitor(Opcodes.ASM9,w){
      public MethodVisitor visitMethod(int a,String name,String d,String sig,String[] ex){
       return new MethodVisitor(Opcodes.ASM9,super.visitMethod(a,name,d,sig,ex)){
        public void visitMethodInsn(int op,String owner,String method,String desc,boolean itf){
         if(owner.equals("org/lwjgl/stb/STBImage")){
          if(op!=Opcodes.INVOKESTATIC||!allowed.contains(method+desc))throw new IllegalStateException(n+" "+method+desc);
          owner="digital33/image/VitaImage";count[0]++;
         }
         super.visitMethodInsn(op,owner,method,desc,itf);
        }
       };
      }
     },0);
     if(count[0]>0){bytes=w.toByteArray();classes++;calls+=count[0];System.out.println(n+" "+count[0]);}
    }
    ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(bytes);out.closeEntry();
   }
  }
  System.out.println("Classes="+classes+" calls="+calls);
 }
}
