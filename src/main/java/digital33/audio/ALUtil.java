package digital33.audio;
import java.util.*;
import org.teavm.interop.Address;
public final class ALUtil {
 public static List<String> getStringList(long device,int param){
  Address p=ALC10.string(device,param);if(p.toLong()==0)return null;
  List<String> result=new ArrayList<>();
  for(int i=0;i<65536;){
   if(p.add(i).getByte()==0)return result;
   String value=ALStrings.one(p.add(i));result.add(value);
   while(i<65536&&p.add(i).getByte()!=0)i++;i++;
  }
  throw new IllegalStateException("unterminated device list");
 }
}