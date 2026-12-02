import java.io.*;
import java.nio.file.*;
import java.util.jar.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
public final class PatchGameXml {
    public static void main(String[] args)throws Exception{
        Path src=Paths.get(args[0]),dst=Paths.get(args[1]);
        if(Files.exists(dst))throw new IOException("Refusing to overwrite "+dst);
        int changed=0;
        try(JarFile in=new JarFile(src.toFile());ZipOutputStream out=new ZipOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){
            java.util.Enumeration<JarEntry> entries=in.entries();
            while(entries.hasMoreElements()){
                JarEntry e=entries.nextElement();
                byte[] bytes;
                try(InputStream s=in.getInputStream(e)){bytes=s.readAllBytes();}
                String n=e.getName();
                if(n.endsWith(".class")&&!n.startsWith("org/")&&!n.startsWith("com/codedisaster/")&&!n.startsWith("META-INF/")){
                    final boolean[] touched={false};
                    ClassReader r=new ClassReader(bytes);
                    ClassWriter w=new ClassWriter(0);
                    r.accept(new ClassRemapper(w,new Remapper(Opcodes.ASM9){
                        @Override public String map(String name){
                            if("org/jdom2/input/SAXBuilder".equals(name)){touched[0]=true;return "digital33/VitaSaxBuilder";}
                            return name;
                        }
                    }),0);
                    if(touched[0]){bytes=w.toByteArray();changed++;System.out.println(n);}
                }
                ZipEntry o=new ZipEntry(n);o.setTime(e.getTime());out.putNextEntry(o);out.write(bytes);out.closeEntry();
            }
        }
        System.out.println("Classes remapped: "+changed);
    }
}
