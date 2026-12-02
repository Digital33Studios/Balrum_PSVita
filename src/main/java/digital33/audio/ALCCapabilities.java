package digital33.audio;
public final class ALCCapabilities {
 public final boolean OpenALC10,OpenALC11,ALC_EXT_EFX,ALC_ENUMERATE_ALL_EXT;
 ALCCapabilities(long dev){
  int major=ALC10.alcGetInteger(dev,0x1000),minor=ALC10.alcGetInteger(dev,0x1001);
  OpenALC10=major>=1;OpenALC11=major>1||(major==1&&minor>=1);
  ALC_EXT_EFX=ALC10.hasExtension(dev,"ALC_EXT_EFX");
  ALC_ENUMERATE_ALL_EXT=ALC10.hasExtension(dev,"ALC_ENUMERATE_ALL_EXT");
 }
}