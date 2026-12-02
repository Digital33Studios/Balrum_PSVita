import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import digital33.map.MapCodec;
import owl_var_objects.SaveMap2;
public final class ConvertMaps {
    public static void main(String[] args)throws Exception{
        Path input=Paths.get(args[0]),out=Paths.get(args[1]);Files.createDirectories(out);
        List<String> names=new ArrayList<>();
        long total=0,bytes=0;int count=0;
        try(java.util.stream.Stream<Path> paths=Files.list(input)){
            for(Path p:(Iterable<Path>)paths.sorted()::iterator){
                String name=p.getFileName().toString();if(!name.endsWith(".obc"))continue;
                SaveMap2 original=MapInventory.read(p);
                String converted=name+".d33map";Path dst=out.resolve(converted);
                try(OutputStream stream=new GZIPOutputStream(Files.newOutputStream(dst,StandardOpenOption.CREATE_NEW))){MapCodec.write(original,stream);}
                SaveMap2 loaded;
                try(InputStream stream=new GZIPInputStream(Files.newInputStream(dst))){loaded=MapCodec.read(stream);}
                long h=MapCodec.digest(original);
                if(h!=MapCodec.digest(loaded))throw new AssertionError(name);
                ByteArrayOutputStream a=new ByteArrayOutputStream(),b=new ByteArrayOutputStream();
                MapCodec.write(original,a);MapCodec.write(loaded,b);
                if(!Arrays.equals(a.toByteArray(),b.toByteArray()))throw new AssertionError("byte parity "+name);
                System.out.println(name+" "+MapCodec.tiles(original)+" "+h);
                names.add(name);count++;total+=MapCodec.tiles(original);bytes+=Files.size(dst);
            }
        }
        Files.write(out.resolve("manifest.txt"),names,java.nio.charset.StandardCharsets.UTF_8,StandardOpenOption.CREATE_NEW);
        System.out.println("map corpus: "+count+" maps "+total+" tiles");
        System.err.println("packed bytes="+bytes);
    }
}
