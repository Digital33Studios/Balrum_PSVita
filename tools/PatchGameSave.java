import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
public final class PatchGameSave {
 public static void main(String[] args)throws Exception{
  Path src=Paths.get(args[0]),dst=Paths.get(args[1]);if(Files.exists(dst))throw new IOException("Refusing overwrite");
  Set<String> allocate=new HashSet<>(Files.readAllLines(Paths.get(args[2])));
  boolean patchStreams=Boolean.parseBoolean(args[3]);int constructors=0,streams=0;
  try(JarFile jar=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
   Enumeration<JarEntry> en=jar.entries();while(en.hasMoreElements()){
    JarEntry e=en.nextElement();String n=e.getName();byte[] b;try(InputStream in=jar.getInputStream(e)){b=in.readAllBytes();}
    if(n.endsWith(".class")){
     String cn=n.substring(0,n.length()-6);boolean construct=allocate.contains(cn);
     boolean stream=patchStreams&&(cn.equals("gamedir/Globals")||cn.equals("owl_var_objects/SaveFileNamesAndCharLastSave")||cn.equals("savesystem/Save")||cn.equals("savesystem/Load"));
     if(construct||stream){
      ClassReader r=new ClassReader(b);ClassWriter w=new ClassWriter(0);
      ClassRemapper remap=new ClassRemapper(w,new Remapper(Opcodes.ASM9){
       public String map(String t){
        if(stream&&t.equals("java/io/ObjectInputStream"))return "digital33/save/SaveInput";
        if(stream&&t.equals("java/io/ObjectInput"))return "digital33/save/SaveInput";
        if(stream&&t.equals("java/io/ObjectOutputStream"))return "digital33/save/SaveOutput";
        return t;
       }
      });
      r.accept(new ClassVisitor(Opcodes.ASM9,remap){
       public MethodVisitor visitMethod(int a,String name,String desc,String sig,String[] ex){
        if(construct&&name.equals("<init>")&&desc.equals("(Ldigital33/save/Allocate;)V"))throw new IllegalStateException("constructor collision");
        return new MethodVisitor(Opcodes.ASM9,super.visitMethod(a,name,desc,sig,ex)){
         public void visitMethodInsn(int op,String owner,String method,String d,boolean itf){
          if(stream&&owner.equals("java/io/ObjectInput")){op=Opcodes.INVOKEVIRTUAL;itf=false;}
          super.visitMethodInsn(op,owner,method,d,itf);
         }
        };
       }
       public void visitEnd(){
        if(construct){
         MethodVisitor m=super.visitMethod(Opcodes.ACC_PUBLIC,"<init>","(Ldigital33/save/Allocate;)V",null,null);
         m.visitCode();m.visitVarInsn(Opcodes.ALOAD,0);m.visitMethodInsn(Opcodes.INVOKESPECIAL,"java/lang/Object","<init>","()V",false);m.visitInsn(Opcodes.RETURN);m.visitMaxs(1,2);m.visitEnd();
        }super.visitEnd();
       }
      },0);
      b=w.toByteArray();if(construct)constructors++;if(stream)streams++;
     }
    }
    ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(b);out.closeEntry();
   }
  }
  System.out.println("Hydration constructors="+constructors+" stream classes="+streams);
 }
}
