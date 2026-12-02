import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.commons.*;
public final class PatchLegacyProfile {
 static boolean flag(FieldInsnNode f){return f.desc.equals("Z")&&((f.owner.equals("gamedir/Globals")&&(f.name.equals("modernSystem")||f.name.equals("pixelbufferobjectSupported")))||(f.owner.equals("guisystem/escapemenu/Save_Load_Config")&&f.name.equals("modernOpenGLSet")));}
 static AbstractInsnNode next(AbstractInsnNode n){do{n=n.getNext();}while(n!=null&&n.getOpcode()<0);return n;}
 public static void main(String[] args)throws Exception{
  Path src=Paths.get(args[0]),dst=Paths.get(args[1]);if(Files.exists(dst))throw new IOException("Refusing overwrite");
  int changes=0,branches=0,flags=0;
  try(JarFile jar=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
   Enumeration<JarEntry> entries=jar.entries();while(entries.hasMoreElements()){
    JarEntry e=entries.nextElement();String name=e.getName();byte[] b;try(InputStream in=jar.getInputStream(e)){b=in.readAllBytes();}
    if(name.endsWith(".class")&&!name.startsWith("org/")&&!name.startsWith("com/codedisaster/")&&!name.startsWith("META-INF/")){
     ClassNode node=new ClassNode();new ClassReader(b).accept(node,0);boolean touched=false;
     for(MethodNode m:node.methods){
      if(node.name.equals("gamedir/GLFW_System")&&m.name.equals("dummyDisplayTest")&&m.desc.equals("()Z")){
       // The original routine probes a desktop shader and returns whether modern GL is usable.
       m.instructions.clear();m.tryCatchBlocks.clear();m.localVariables=null;m.visibleLocalVariableAnnotations=null;m.invisibleLocalVariableAnnotations=null;
       m.instructions.add(new InsnNode(Opcodes.ICONST_0));m.instructions.add(new InsnNode(Opcodes.IRETURN));m.maxStack=1;m.maxLocals=0;touched=true;System.out.println("Vita profile: modern shader probe unavailable");
      }
      for(AbstractInsnNode n:m.instructions.toArray()){
       if(!(n instanceof FieldInsnNode)||!flag((FieldInsnNode)n))continue;
       if(n.getOpcode()==Opcodes.GETSTATIC){
        AbstractInsnNode q=next(n);
        if(q instanceof JumpInsnNode&&(q.getOpcode()==Opcodes.IFEQ||q.getOpcode()==Opcodes.IFNE)){
         // No stack effect remains; the selected original branch is unchanged.
         if(q.getOpcode()==Opcodes.IFEQ)m.instructions.set(q,new JumpInsnNode(Opcodes.GOTO,((JumpInsnNode)q).label));
         else m.instructions.remove(q);
         m.instructions.remove(n);branches++;
        }else m.instructions.set(n,new InsnNode(Opcodes.ICONST_0));
        touched=true;flags++;
       }else if(n.getOpcode()==Opcodes.PUTSTATIC){
        InsnList v=new InsnList();v.add(new InsnNode(Opcodes.POP));v.add(new InsnNode(Opcodes.ICONST_0));m.instructions.insertBefore(n,v);touched=true;flags++;
       }
      }
     }
     final boolean[] remapped={false};
     ClassWriter w=new ClassWriter(0);
     node.accept(new ClassRemapper(w,new Remapper(Opcodes.ASM9){
      public String map(String t){
       String r=null;
       if(t.equals("org/lwjgl/opengl/GL")||t.equals("org/lwjgl/opengl/GLCapabilities"))r="digital33/gl/"+t.substring(t.lastIndexOf('/')+1);
       if(t.equals("org/lwjgl/system/Platform")||t.equals("org/lwjgl/Version"))r="digital33/glfw/"+t.substring(t.lastIndexOf('/')+1);
       if(r!=null){remapped[0]=true;return r;}return t;
      }
     }));
     if(touched||remapped[0]){b=w.toByteArray();changes++;System.out.println(name);}
    }
    ZipEntry o=new ZipEntry(name);o.setTime(e.getTime());out.putNextEntry(o);out.write(b);out.closeEntry();
   }
  }
  System.out.println("Classes="+changes+" flags="+flags+" branches="+branches);
 }
}
