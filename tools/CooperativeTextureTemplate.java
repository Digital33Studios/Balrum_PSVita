package tasks;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import balconytools.*;
import owl_var_objects.*;
/** Transplanted into the original non-PBO task, keeping its constructor and completion code. */
public abstract class CooperativeTextureTemplate extends Task {
 private StreamingTexture_nonPBO_fromCache textureHandle;
 private String nameS;
 private boolean loadingFile;
 private ByteBuffer tbuffer;
 private RandomAccessFile texture_File;
 private FileChannel inChannel;
 @Override public int task_Coordinator_Logic(){
  if(signalingObj.hasItFinished())return 1;
  try{
   if(inChannel==null){
    int bytes=Math.multiplyExact(Math.multiplyExact(textureHandle.w,textureHandle.h),textureHandle.csatornak);
    if(textureHandle.parts<=0||bytes%textureHandle.parts!=0)throw new IOException("texture partition");
    tbuffer=ByteBuffer.allocateDirect(bytes/textureHandle.parts);
    texture_File=new RandomAccessFile(FilePathHandlerOWL.getStringPath(FilePathHandlerOWL.cache_gfx,nameS),"r");
    inChannel=texture_File.getChannel();
    if(inChannel.size()!=bytes)throw new IOException("texture cache length");
    logicForWorkDone(); // original GL initialization branch
    return 0;
   }
   tbuffer.clear();
   while(tbuffer.hasRemaining()){int n=inChannel.read(tbuffer);if(n<=0)throw new EOFException("short texture slice");}
   tbuffer.flip();
   boolean finished=logicForWorkDone(); // original upload, flags and EOF checks
   if(finished){
    if(inChannel.position()!=inChannel.size())throw new IOException("early texture completion");
    texture_File.close();tbuffer=null;inChannel=null;texture_File=null;
   }
   return 0;
  }catch(IOException e){
   try{if(texture_File!=null)texture_File.close();}catch(IOException ignored){}
   tbuffer=null;inChannel=null;texture_File=null;
   throw new IllegalStateException("Texture "+nameS,e);
  }
 }
}
