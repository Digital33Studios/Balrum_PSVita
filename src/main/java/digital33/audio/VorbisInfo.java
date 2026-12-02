package digital33.audio;
public final class VorbisInfo {
 int channels,rate;
 public static VorbisInfo malloc(){return new VorbisInfo();}
 public int channels(){return channels;}
 public int sample_rate(){return rate;}
}
