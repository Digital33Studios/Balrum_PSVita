import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import owl_var_objects.*;
public class MapInventory {
    static SaveMap2 read(Path p)throws Exception{
        try(ObjectInputStream in=new ObjectInputStream(new BufferedInputStream(new GZIPInputStream(Files.newInputStream(p))))){
            in.setObjectInputFilter(info->{
                if(info.depth()>32||info.references()>5000000||info.arrayLength()>2000000)return ObjectInputFilter.Status.REJECTED;
                Class<?> c=info.serialClass(); if(c==null)return ObjectInputFilter.Status.UNDECIDED;
                while(c.isArray())c=c.getComponentType();
                if(c.isPrimitive()||c==SaveMap2.class||c==Tile_toGame.class||c==Container_toGame_Data.class||c==ArrayList.class||c==Short.class||c==Number.class||c==Object.class)return ObjectInputFilter.Status.ALLOWED;
                return ObjectInputFilter.Status.REJECTED;
            });
            Object root=in.readObject();
            if(!(root instanceof SaveMap2))throw new IOException("unexpected root "+root.getClass());
            return (SaveMap2)root;
        }
    }
    public static void main(String[] args)throws Exception{
        int good=0,bad=0;long all=0;int max=0;String maxname="";
        try(java.util.stream.Stream<Path> paths=Files.list(Paths.get(args[0]))){
            for(Path p:(Iterable<Path>)paths.sorted()::iterator){
                if(!p.getFileName().toString().endsWith(".obc"))continue;
                try{
                    SaveMap2 m=read(p);
                    int tiles=0,nonNull=0,items=0;
                    IdentityHashMap<Tile_toGame,Boolean> identity=new IdentityHashMap<>();
                    for(Tile_toGame[] row:m.MAPtoGame){if(row==null)continue;tiles+=row.length;for(Tile_toGame t:row)if(t!=null){nonNull++;identity.put(t,true);}}
                    for(Container_toGame_Data c:m.containerData)if(c!=null&&c.idsInContainer!=null)items+=c.idsInContainer.size();
                    System.out.println(p.getFileName()+" "+m.MAPtoGame.length+" tiles="+tiles+" nonNull="+nonNull+" unique="+identity.size()+" containers="+m.containerData.size()+" items="+items);
                    good++;all+=tiles;if(tiles>max){max=tiles;maxname=p.getFileName().toString();}
                }catch(Exception e){bad++;System.out.println("FAIL "+p.getFileName()+" "+e);}
            }
        }
        System.out.println("maps="+good+" rejected="+bad+" totalTiles="+all+" max="+max+" maxMap="+maxname);
    }
}
