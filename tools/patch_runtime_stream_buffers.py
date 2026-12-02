"""Increase streaming buffers; preserve compressor, file formats and transaction semantics."""
import pathlib,sys,re
root=pathlib.Path(sys.argv[1])
for file,site,size,old in [
 ("java/io/InputStream.c",44171,32768,2048),
 ("java/util/zip/GZIPInputStream.c",44175,8192,512),
 ("java/util/zip/GZIPOutputStream.c",258055,8192,512)]:
 p=root/"classes"/file;s=p.read_text()
 marker="/* D33 larger streaming buffer */"
 if marker in s:continue
 pat=rf"(?m)^([ \t]*)(TEAVM_WITH_CALL_SITE_ID\({site},[^\n]+INT32_C\({old}\)[^\n]*;|teavm_local_\d+ = TEAVM_WITH_CALL_SITE_ID\({site},[^\n]+INT32_C\({old}\)[^\n]*;)$"
 s,n=re.subn(pat,lambda m:m[1]+marker+"\n"+m[1]+m[2].replace(f"INT32_C({old})",f"INT32_C({size})"),s)
 assert n==1,(file,n)
 p.write_text(s)
 print(file,old,"->",size)
p=root/"classes/guisystem/escapemenu/LoadSave.c";s=p.read_text()
if "D33 save duration counters" not in s:
 for site,slot in [(157366,13),(157386,14),(157405,15)]:
  pat=rf"(?m)^([ ]*)(TEAVM_WITH_CALL_SITE_ID\({site}, meth_s_Save_[^\n]+;)$"
  s,n=re.subn(pat,lambda m:m[1]+"{ uint32_t d33_save_stamp=d33_perf_detail_begin("+str(slot)+");\n"+m[0]+"\n"+m[1]+"  d33_perf_detail_end("+str(slot)+",d33_save_stamp); }",s)
  assert n==1,(site,n)
 p.write_text('#include "vita_timing.h"\n/* D33 save duration counters */\n'+s)
