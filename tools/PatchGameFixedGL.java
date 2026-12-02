import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
public final class PatchGameFixedGL {
    private static final Set<String> signatures=new HashSet<>(Arrays.asList("glDisableClientState(I)V",
        "glEnableClientState(I)V",
        "glLoadIdentity()V",
        "glMatrixMode(I)V",
        "glOrtho(DDDDDD)V",
        "glTexEnvi(III)V",
        "glTranslatef(FFF)V",
        "glBindTexture(II)V",
        "glBlendFunc(II)V",
        "glClear(I)V",
        "glClearColor(FFFF)V",
        "glDepthMask(Z)V",
        "glDisable(I)V",
        "glEnable(I)V",
        "glFinish()V",
        "glFlush()V",
        "glGetError()I",
        "glReadBuffer(I)V",
        "glTexParameteri(III)V",
        "glViewport(IIII)V",
        "glActiveTexture(I)V",
        "glBlendFuncSeparate(IIII)V",
        "glGenTextures()I",
        "glDeleteTextures(I)V",
        "glGetInteger(I)I",
        "glGetString(I)Ljava/lang/String;",
        "glVertexPointer(IIILjava/nio/FloatBuffer;)V",
        "glColorPointer(IIILjava/nio/FloatBuffer;)V",
        "glTexCoordPointer(IIILjava/nio/FloatBuffer;)V",
        "glDrawArrays(III)V",
        "glTexImage2D(IIIIIIIILjava/nio/ByteBuffer;)V",
        "glTexSubImage2D(IIIIIIIILjava/nio/ByteBuffer;)V"));
    private static final Set<String> glOwners=new HashSet<>(Arrays.asList("org/lwjgl/opengl/GL11","org/lwjgl/opengl/GL11C","org/lwjgl/opengl/GL13C","org/lwjgl/opengl/GL14C"));
    public static void main(String[] args)throws Exception{
        Path src=Paths.get(args[0]),dst=Paths.get(args[1]);
        if(Files.exists(dst))throw new IOException("Refusing to overwrite "+dst);
        int changed=0,total=0;
        Map<String,Integer> counts=new TreeMap<>();
        Set<String> remaining=new TreeSet<>();
        try(JarFile in=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
            Enumeration<JarEntry> entries=in.entries();
            while(entries.hasMoreElements()){
                JarEntry e=entries.nextElement();byte[] bytes;
                try(InputStream s=in.getInputStream(e)){bytes=s.readAllBytes();}
                String n=e.getName();
                if(n.endsWith(".class")&&!n.startsWith("org/")&&!n.startsWith("com/codedisaster/")&&!n.startsWith("META-INF/")){
                    final int[] touched={0};ClassReader r=new ClassReader(bytes);ClassWriter w=new ClassWriter(0);
                    r.accept(new ClassVisitor(Opcodes.ASM9,w){
                        @Override public MethodVisitor visitMethod(int access,String name,String desc,String signature,String[] ex){
                            return new MethodVisitor(Opcodes.ASM9,super.visitMethod(access,name,desc,signature,ex)){
                                @Override public void visitMethodInsn(int op,String owner,String method,String d,boolean itf){
                                    String key=method+d, newOwner=null;
                                    if(glOwners.contains(owner)){
                                        if(signatures.contains(key))newOwner="digital33/gl/FixedGL";
                                        else remaining.add(owner+"."+key);
                                    }
                                    if(owner.equals("org/lwjgl/BufferUtils")&&(key.equals("createByteBuffer(I)Ljava/nio/ByteBuffer;")||key.equals("createFloatBuffer(I)Ljava/nio/FloatBuffer;")))newOwner="digital33/gl/VitaBuffers";
                                    if(owner.equals("org/lwjgl/system/MemoryUtil")&&key.equals("memAlloc(I)Ljava/nio/ByteBuffer;"))newOwner="digital33/gl/VitaBuffers";
                                    if(newOwner!=null){
                                        if(op!=Opcodes.INVOKESTATIC)throw new IllegalStateException("expected static call "+owner+"."+key);
                                        counts.merge(owner+"."+key,1,Integer::sum);touched[0]++;owner=newOwner;
                                    }
                                    super.visitMethodInsn(op,owner,method,d,itf);
                                }
                            };
                        }
                    },0);
                    if(touched[0]!=0){bytes=w.toByteArray();changed++;total+=touched[0];System.out.println(n+" "+touched[0]);}
                }
                ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(bytes);out.closeEntry();
            }
        }
        for(Map.Entry<String,Integer> x:counts.entrySet())System.out.println("API "+x.getValue()+" "+x.getKey());
        for(String x:remaining)System.out.println("UNMAPPED "+x);
        System.out.println("Classes patched: "+changed+" calls: "+total+" distinct signatures: "+counts.size());
    }
}
