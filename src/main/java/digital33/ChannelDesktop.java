package digital33;
import digital33.io.*;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
public final class ChannelDesktop {
    public static void main(String[] args)throws Exception{
        for(String p:args){
            final RandomAccessFile f=new RandomAccessFile("original/"+p,"r");
            final FileChannel c=f.getChannel();
            try(SeekableChannel x=new SeekableChannel(){
                public int read(ByteBuffer dst)throws IOException{return c.read(dst);}
                public boolean isOpen(){return c.isOpen();}
                public void close()throws IOException{f.close();}
                public long size()throws IOException{return c.size();}
                public long position()throws IOException{return c.position();}
                public SeekableChannel position(long pos)throws IOException{c.position(pos);return this;}
            }){System.out.println(p+" "+ChannelProbe.digest(x));}
        }
        System.out.println("channel checks passed");
    }
}