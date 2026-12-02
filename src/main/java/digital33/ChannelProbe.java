package digital33;
import digital33.io.*;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
public final class ChannelProbe {
    public static String digest(SeekableChannel c)throws IOException{
        long size=c.size(); int h=1; long count=0;
        ByteBuffer b=ByteBuffer.allocateDirect(16391);
        while(true){b.clear();b.position(3);int n=c.read(b);if(n==-1)break;if(n==0)throw new IOException("no progress");
            if(b.position()!=n+3)throw new AssertionError("position");
            b.flip();b.position(3);while(b.hasRemaining()){h=31*h+(b.get()&255);count++;}
        }
        if(count!=size||c.position()!=size)throw new AssertionError("size");
        c.position(size/2);b.clear();b.limit(127);int n=c.read(b);b.flip();int mid=1;
        while(b.hasRemaining())mid=31*mid+(b.get()&255);
        if(c.position()!=size/2+n||c.size()!=size||c.position()!=size/2+n)throw new AssertionError("seek/size");
        c.position(size+17);b.clear();if(c.read(b)!=-1)throw new AssertionError("EOF");
        b.limit(0);if(c.read(b)!=0)throw new AssertionError("empty");
        return size+":"+h+":"+mid;
    }
    public static void main(String[] args)throws Exception{
        String[] files={"files/cache/gfx/armor_shieldkerek","files/cache/sounds/ambient_01","files/cache/spritedata/xml_allinonecache.chc"};
        for(int i=0;i<files.length;i++){
            if(i==0){try(VitaRandomAccess f=new VitaRandomAccess(files[i],"r")){
                VitaFileChannel c=f.getChannel();System.out.println(files[i]+" "+digest(c));f.close();if(c.isOpen())throw new AssertionError("closed");
                try{c.position();throw new AssertionError("closed position");}catch(IOException expected){}
            }}else{try(SeekableChannel c=VitaChannels.newByteChannel(Paths.get(files[i]))){System.out.println(files[i]+" "+digest(c));}}
        }
        try(ReadableChannel r=VitaChannels.newChannel(new ByteArrayInputStream(new byte[]{1,2,3}))){
            ByteBuffer b=ByteBuffer.allocate(4);if(r.read(b)!=3||r.read(b)!=-1)throw new AssertionError("stream");
        }
        System.out.println("channel checks passed");
    }
}