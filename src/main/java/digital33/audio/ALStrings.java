package digital33.audio;
import org.teavm.interop.Address;
import java.nio.charset.StandardCharsets;
final class ALStrings {
 static byte[] utf8(CharSequence value){return (value.toString()+"\0").getBytes(StandardCharsets.UTF_8);}
 static String one(Address p){if(p.toLong()==0)return null;int n=0;while(n<65536&&p.add(n).getByte()!=0)n++;if(n==65536)throw new IllegalStateException("unterminated audio string");byte[] a=new byte[n];Address.moveMemoryBlock(p,Address.ofData(a),n);return new String(a,StandardCharsets.UTF_8);}
}