import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.commons.*;
public final class PatchGameScheduler {
 static final String task="tasks/TextureLoad_Async_nonPBO_fromCache", manager="gamedir/Textures_Task_Manager";
 static AbstractInsnNode next(AbstractInsnNode x){do{x=x.getNext();}while(x!=null&&x.getOpcode()<0);return x;}
 public static void main(String[] a)throws Exception{
  Path src=Paths.get(a[0]),dst=Paths.get(a[1]);if(Files.exists(dst))throw new IOException("Refusing overwrite");
  ClassNode template=new ClassNode();new ClassReader(Files.readAllBytes(Paths.get(a[2]))).accept(new ClassRemapper(template,new Remapper(Opcodes.ASM9){
   public String map(String t){
    if(t.equals("tasks/CooperativeTextureTemplate"))return task;
    if(t.equals("java/io/RandomAccessFile"))return "digital33/io/VitaRandomAccess";
    if(t.equals("java/nio/channels/FileChannel"))return "digital33/io/VitaFileChannel";
    return t;
   }
  }),0);
  MethodNode coordinator=template.methods.stream().filter(m->m.name.equals("task_Coordinator_Logic")).findFirst().get();
  int changed=0,timing=0;
  try(JarFile jar=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
   Enumeration<JarEntry> en=jar.entries();while(en.hasMoreElements()){
    JarEntry e=en.nextElement();String n=e.getName();byte[] b;try(InputStream in=jar.getInputStream(e)){b=in.readAllBytes();}
    if(n.equals(task+".class")||n.equals(manager+".class")||n.equals("boot/Boot.class")||n.equals("balconytools/Sync2.class")){
     ClassNode c=new ClassNode();new ClassReader(b).accept(c,0);
     if(c.name.equals(task)){c.methods.add(coordinator);}
     if(c.name.equals(manager)){
      if(!c.fields.removeIf(f->f.name.equals("pool")))throw new IOException("missing pool");
      for(MethodNode m:c.methods){
       if(m.name.equals("<clinit>")){
        AbstractInsnNode first=m.instructions.getFirst();while(first.getOpcode()<0)first=first.getNext();
        AbstractInsnNode second=next(first);
        if(!(first instanceof MethodInsnNode)||!((MethodInsnNode)first).owner.equals("java/util/concurrent/Executors")||!(second instanceof FieldInsnNode)||!((FieldInsnNode)second).name.equals("pool"))throw new IOException("pool init mismatch");
        m.instructions.remove(first);m.instructions.remove(second);
       }
       if(m.name.equals("addAnOWL_Thread")){
        AbstractInsnNode start=null,end=null;
        for(AbstractInsnNode x:m.instructions.toArray()){
         if(x instanceof FieldInsnNode&&((FieldInsnNode)x).name.equals("pool"))start=x;
         if(x instanceof MethodInsnNode&&((MethodInsnNode)x).name.equals("submit"))end=next(x);
        }
        if(start==null||end==null||end.getOpcode()!=Opcodes.POP)throw new IOException("submit mismatch");
        for(AbstractInsnNode x=start;;){AbstractInsnNode q=x.getNext();m.instructions.remove(x);if(x==end)break;x=q;}
       }
      }
     }
     for(MethodNode m:c.methods)for(AbstractInsnNode x:m.instructions.toArray())if(x instanceof MethodInsnNode){
      MethodInsnNode q=(MethodInsnNode)x;
      if(q.owner.equals("java/lang/Thread")&&(q.name.equals("sleep")||q.name.equals("yield"))){q.owner="digital33/runtime/VitaTiming";timing++;}
      if(q.owner.equals("java/lang/Runtime")&&q.name.equals("availableProcessors")){q.owner="digital33/runtime/VitaTiming";q.desc="(Ljava/lang/Runtime;)I";q.setOpcode(Opcodes.INVOKESTATIC);timing++;}
     }
     ClassWriter w=new ClassWriter(0);c.accept(w);b=w.toByteArray();changed++;System.out.println(n);
    }
    ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(b);out.closeEntry();
   }
  }
  System.out.println("Classes="+changed+" timingCalls="+timing);
 }
}
