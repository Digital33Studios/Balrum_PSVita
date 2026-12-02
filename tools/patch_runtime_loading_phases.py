"""Measure boot stages and map-transition subcalls; optimize selected sprite cache functions only."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/boot/Boot.c";s=p.read_text()
if "D33 precise boot timing" not in s:
    sites={1182:"native libraries",1184:"config read",1186:"GLFW",1188:"legacy GL",1191:"color data",1192:"boot texture cache",1194:"boot texture upload",1196:"audio",1197:"full texture cache",1199:"textures",1200:"large textures",1204:"map database",1212:"NPC database",1214:"fonts",1217:"texts",1219:"clear temp",1222:"item database",1225:"sprite cache",1239:"surroundings",1245:"dialogue translations",1246:"dialogue database",1255:"mouse map",1256:"palette",1260:"menu map read",1263:"menu world",1265:"GUI",1276:"lighting",1287:"config write"}
    for site,label in sites.items():
        if site==1184:continue # conditional expression, not a standalone call
        pat=rf"(?m)^([ ]*)(TEAVM_WITH_CALL_SITE_ID\({site},[^\n]+;)$"
        s,n=re.subn(pat,lambda m:m[1]+'{ d33_perf_mark("boot '+label+'");uint32_t d33_t=d33_perf_clock();\n'+m[0]+'\n'+m[1]+'  d33_perf_event("boot '+label+'",d33_t); }',s)
        assert n==1,(site,n)
    # Explicitly label calls that formerly inherited "vitaGL swap".
    for callee,label in [("meth_g_Textures_Task_Manager_excecuteAndRemove_A_FinishedTask","boot texture task"),("meth_b_BootRender_render","boot loading screen"),("meth_s_Sprites_Global_DATA_computeDataAndBuildCaches_allInOneIfNeeded","boot sprite cache check")]:
        pat=rf"(?m)^([ ]*)(.*TEAVM_WITH_CALL_SITE_ID\(\d+, {callee}\()"
        s,n=re.subn(pat,lambda m:m[1]+'d33_perf_mark("'+label+'");\n'+m[0],s)
        assert n>0,callee
    p.write_text('#include "vita_timing.h"\n/* D33 precise boot timing */\n'+s)
p=root/"classes/gamedir/WorldLoad.c";s=p.read_text()
if "D33 map transition events" not in s:
    for site,label in [(222709,"map save outgoing"),(222710,"map read incoming"),(222711,"map place player and pet"),(222715,"map fog of war")]:
        pat=rf"(?m)^([ ]*)(TEAVM_WITH_CALL_SITE_ID\({site},[^\n]+;)$"
        s,n=re.subn(pat,lambda m:m[1]+'{ d33_perf_mark("'+label+'");uint32_t d33_t=d33_perf_clock();\n'+m[0]+'\n'+m[1]+'  d33_perf_event("'+label+'",d33_t); }',s)
        assert n==1,(site,n)
    p.write_text('#include "vita_timing.h"\n/* D33 map transition events */\n'+s)
# Group 21 includes core runtime, so optimize only named sprite-cache routines.
p=root/"classes/sprites/Sprites_Global_DATA.c";s=p.read_text()
if "D33 selective sprite optimization" not in s:
    for name in ("readDataFromCaches_allInOne","injectDatas"):
        a="void meth_s_Sprites_Global_DATA_"+name+"("
        assert s.count(a)==1
        s=s.replace(a,'__attribute__((optimize("O1","wrapv","no-strict-aliasing","no-delete-null-pointer-checks","no-optimize-sibling-calls"))) '+a)
    p.write_text("/* D33 selective sprite optimization */\n"+s)
