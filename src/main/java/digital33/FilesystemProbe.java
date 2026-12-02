package digital33;
import java.io.*;
import java.nio.file.*;
import java.util.*;
public final class FilesystemProbe {
 private static byte[] read(File f)throws IOException{
  ByteArrayOutputStream out=new ByteArrayOutputStream();
  try(InputStream in=new FileInputStream(f)){byte[] buf=new byte[4096];for(int n;(n=in.read(buf))!=-1;)out.write(buf,0,n);}
  return out.toByteArray();
 }
 public static void main(String[] args)throws Exception{
  System.setProperty("user.dir","/");
  File resource=new File("/files/xml/axe.xml");
  if(!resource.isFile()||!resource.canRead())throw new AssertionError("resource stat "+resource);
  File parent=resource.getParentFile();String[] list=parent.list();if(list==null||!Arrays.asList(list).contains("axe.xml"))throw new AssertionError("listing");
  byte[] nativeBytes=NativeFiles.readAll("app0:files/xml/axe.xml");
  byte[] javaBytes=read(resource);if(!Arrays.equals(nativeBytes,javaBytes))throw new AssertionError("resource read");
  File target=File.createTempFile("d33-fs-",".tmp",new File("/files/saves/tmp"));
  File renamed=new File(target.getPath()+".renamed");
  try{
   try(FileOutputStream stream=new FileOutputStream(target)){stream.write(nativeBytes);}
   if(target.length()!=nativeBytes.length||!Arrays.equals(nativeBytes,read(target)))throw new AssertionError("save read/write");
   if(!target.renameTo(renamed))throw new AssertionError("rename");
   if(target.exists()||!renamed.exists())throw new AssertionError("rename state");
   if(!renamed.delete())throw new AssertionError("delete");
  }finally{if(target.exists())target.delete();if(renamed.exists())renamed.delete();}
  System.out.println("Original resource="+nativeBytes.length+" bytes; Java File read/list/write/rename/delete passed");
 }
}
