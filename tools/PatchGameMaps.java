import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
public final class PatchGameMaps {
    public static void main(String[] args)throws Exception{
        Path src=Paths.get(args[0]),dst=Paths.get(args[1]);
        if(Files.exists(dst))throw new IOException("Refusing to overwrite "+dst);
        int patched=0;
        try(JarFile in=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
            Enumeration<JarEntry> entries=in.entries();
            while(entries.hasMoreElements()){
                JarEntry e=entries.nextElement();byte[] bytes;
                try(InputStream s=in.getInputStream(e)){bytes=s.readAllBytes();}
                String n=e.getName();
                if(n.equals("gamedir/Read_Map.class")){
                    ClassReader r=new ClassReader(bytes);ClassWriter w=new ClassWriter(0);
                    final int[] counts={0,0,0,0,0};
                    r.accept(new ClassVisitor(Opcodes.ASM9,w){
                        @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] ex){
                            MethodVisitor target=super.visitMethod(access,name,desc,signature,ex);
                            if(!name.equals("read")||!desc.equals("(IZ)V"))return target;
                            counts[0]++;
                            Remapper m=new Remapper(Opcodes.ASM9){
                                @Override public String map(String type){
                                    if(type.equals("java/io/FileInputStream"))return "digital33/map/MapResourceInput";
                                    if(type.equals("java/io/ObjectInputStream"))return "digital33/map/MapObjectInput";
                                    if(type.equals("java/io/ObjectInput"))return "digital33/map/MapInput";
                                    return type;
                                }
                            };
                            return new MethodRemapper(target,m){
                                @Override public void visitMethodInsn(int op,String owner,String method,String d,boolean itf){
                                    if(owner.equals("java/io/FileInputStream")){
                                        if(!method.equals("<init>")||!d.equals("(Ljava/io/File;)V"))throw new IllegalStateException(owner+" "+method+d);
                                        counts[1]++;
                                    }else if(owner.equals("java/io/ObjectInputStream")){
                                        if(!method.equals("<init>")||!d.equals("(Ljava/io/InputStream;)V"))throw new IllegalStateException(owner+" "+method+d);
                                        counts[2]++;
                                    }else if(owner.equals("java/io/ObjectInput")){
                                        if(method.equals("readObject")&&d.equals("()Ljava/lang/Object;"))counts[3]++;
                                        else if(method.equals("close")&&d.equals("()V"))counts[4]++;
                                        else throw new IllegalStateException(owner+" "+method+d);
                                    }
                                    super.visitMethodInsn(op,owner,method,d,itf);
                                }
                            };
                        }
                    },0);
                    if(counts[0]!=1||counts[1]!=1||counts[2]!=1||counts[3]!=1||counts[4]<1)throw new IOException("Unexpected map call counts "+Arrays.toString(counts));
                    bytes=w.toByteArray();patched++;
                    System.out.println("Read_Map.read call counts "+Arrays.toString(counts));
                }
                ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(bytes);out.closeEntry();
            }
        }
        if(patched!=1)throw new IOException("Expected one map class");
        System.out.println("Classes remapped: "+patched);
    }
}
