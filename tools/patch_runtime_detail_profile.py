"""Sample named high-level calls without changing original game logic."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
groups={
"Game_Logic.c":{15928:0,15991:0,15937:1,15943:2,15944:3,15940:3,15951:3,15976:3,15977:3,15978:3,15974:4,15961:5,15979:5,15971:6,15972:6,15973:6,15969:6,15947:7},
"Balrum.c":{952:8,953:8,955:9},
"Main_Render.c":{16429:10,16431:11,16453:12,16454:12}
}
for name,sites in groups.items():
 p=root/"classes/gamedir"/name;s=p.read_text()
 if "D33 detailed sampled profiling" in s:continue
 for call,slot in sites.items():
  pattern=rf"(?m)^([ \t]*)(TEAVM_WITH_CALL_SITE_ID\({call},[^\n]+\);)$"
  def patch(m):
   indent,line=m.groups()
   return indent+"{ uint32_t d33_stamp=d33_perf_detail_begin("+str(slot)+");\n"+indent+"  "+line+"\n"+indent+"  d33_perf_detail_end("+str(slot)+",d33_stamp); }"
  s,n=re.subn(pattern,patch,s)
  assert n==1,(name,call,n)
 p.write_text('#include "vita_timing.h"\n/* D33 detailed sampled profiling */\n'+s)
