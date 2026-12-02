package digital33.audio;
public final class ALC {
 public static ALCCapabilities createCapabilities(long device){return new ALCCapabilities(device);}
 public static void destroy(){} // Statically linked library; device/context teardown uses ALC10.
}