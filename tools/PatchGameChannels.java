import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
public final class PatchGameChannels {
    private static final Map<String,String> types=new HashMap<>();
    static {
        types.put("java/io/RandomAccessFile","digital33/io/VitaRandomAccess");
        types.put("java/nio/channels/FileChannel","digital33/io/VitaFileChannel");
        types.put("java/nio/channels/SeekableByteChannel","digital33/io/SeekableChannel");
        types.put("java/nio/channels/ReadableByteChannel","digital33/io/ReadableChannel");
        types.put("java/nio/channels/Channels","digital33/io/VitaChannels");
    }
    private static final Set<String> allowed=new HashSet<>(Arrays.asList(
        "java/io/RandomAccessFile.<init>(Ljava/lang/String;Ljava/lang/String;)V",
        "java/io/RandomAccessFile.close()V",
        "java/io/RandomAccessFile.getChannel()Ljava/nio/channels/FileChannel;",
        "java/nio/channels/Channels.newChannel(Ljava/io/InputStream;)Ljava/nio/channels/ReadableByteChannel;",
        "java/nio/channels/FileChannel.close()V","java/nio/channels/FileChannel.isOpen()Z",
        "java/nio/channels/FileChannel.position()J","java/nio/channels/FileChannel.position(J)Ljava/nio/channels/FileChannel;",
        "java/nio/channels/FileChannel.read(Ljava/nio/ByteBuffer;)I","java/nio/channels/FileChannel.size()J",
        "java/nio/channels/ReadableByteChannel.close()V","java/nio/channels/ReadableByteChannel.read(Ljava/nio/ByteBuffer;)I",
        "java/nio/channels/SeekableByteChannel.close()V","java/nio/channels/SeekableByteChannel.read(Ljava/nio/ByteBuffer;)I","java/nio/channels/SeekableByteChannel.size()J"));
    public static void main(String[] args)throws Exception{
        Path src=Paths.get(args[0]),dst=Paths.get(args[1]);
        if(Files.exists(dst))throw new IOException("Refusing to overwrite "+dst);
        int changed=0;
        try(JarFile in=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
            Enumeration<JarEntry> entries=in.entries();
            while(entries.hasMoreElements()){
                JarEntry e=entries.nextElement();byte[] bytes;
                try(InputStream s=in.getInputStream(e)){bytes=s.readAllBytes();}
                String n=e.getName();
                if(n.endsWith(".class")&&!n.startsWith("org/")&&!n.startsWith("com/codedisaster/")&&!n.startsWith("META-INF/")){
                    final boolean[] touched={false};
                    ClassReader r=new ClassReader(bytes);
                    ClassWriter w=new ClassWriter(0);
                    ClassRemapper remap=new ClassRemapper(w,new Remapper(Opcodes.ASM9){
                        @Override public String map(String name){
                            if(types.containsKey(name)){touched[0]=true;return types.get(name);}
                            return name;
                        }
                    });
                    r.accept(new ClassVisitor(Opcodes.ASM9,remap){
                        @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] ex){
                            return new MethodVisitor(Opcodes.ASM9,super.visitMethod(access,name,desc,signature,ex)){
                                @Override public void visitMethodInsn(int op,String owner,String method,String d,boolean itf){
                                    if(types.containsKey(owner)&&!allowed.contains(owner+"."+method+d))throw new IllegalStateException(n+" unsupported "+owner+"."+method+d);
                                    if(owner.equals("java/nio/file/Files")&&(method.equals("newByteChannel")||method.equals("isReadable"))&&name.equals("resourceToByteBuffer")&&(n.equals("balconytools/FilePathHandlerOWL.class")||n.equals("soundsys/AudioPCMCache.class"))){
                                        owner="digital33/io/VitaChannels";touched[0]=true;
                                    }
                                    super.visitMethodInsn(op,owner,method,d,itf);
                                }
                            };
                        }
                    },0);
                    if(touched[0]){bytes=w.toByteArray();changed++;System.out.println(n);}
                }
                ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(bytes);out.closeEntry();
            }
        }
        System.out.println("Classes remapped: "+changed);
    }
}
