"""Fix cache-reader double close; test cache roundtrip and optimize layer1."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/balconytools/XML_CacheHandler.c";s=p.read_text()
if "D33 cache reader single close" not in s:
    a="        TEAVM_WITH_CALL_SITE_ID(36737, TEAVM_METHOD(teavm_local_5, ji_BufferedReader_VT, virt_close)(teavm_local_5));"
    assert s.count(a)==1
    s=s.replace(a,"        /* D33 cache reader single close: final close at 36741 owns reader. */")
    # Reader clears the registration list; re-register before test-only rewrite.
    p.write_text(s)
p=root/"classes/sprites/Sprites_Global_DATA.c";s=p.read_text()
if "D33 probe re-register" not in s:
    a='        TEAVM_WITH_CALL_SITE_ID(14306, meth_b_XML_CacheHandler_writeOutAllCaches(TEAVM_GET_STRING(719)));'
    assert s.count(a)==1
    s=s.replace(a,'        /* D33 probe re-register decoded arrays before write. */\n        TEAVM_WITH_CALL_SITE_ID(14305, meth_s_Sprites_Global_DATA_injectDatas(INT32_C(0)));\n'+a)
    p.write_text(s)
p=root/"classes/gamedir/RenderWith_Legacy.c";s=p.read_text()
if "D33 layer1 native writes" not in s:
    a=s.index("void meth_g_RenderWith_Legacy_layer1(");b=s.index("\n}",a)+2
    body=s[a:b];old="TEAVM_METHOD(teavm_tmp_ptr_0, jn_FloatBuffer_VT, virt_put_1)(teavm_tmp_ptr_0, "
    assert body.count(old)==136
    s=s[:a]+"/* D33 layer1 native writes */\n"+body.replace(old,"d33_ground_put(teavm_tmp_ptr_0, ")+s[b:]
    p.write_text(s)
p=root/"classes/soundsys/SoundSystem.c";s=p.read_text()
if "D33 audio stages" not in s:
    for site,label in [(8596,"audio OpenAL init"),(8600,"audio listener"),(8601,"audio PCM cache"),(8602,"audio database")]:
        pat=rf"(?m)^([ ]*)(TEAVM_WITH_CALL_SITE_ID\({site},[^\n]+;)$"
        s,n=re.subn(pat,lambda m:m[1]+'{ d33_perf_mark("'+label+'");uint32_t d33_t=d33_perf_clock();\n'+m[0]+'\n'+m[1]+'  d33_perf_event("'+label+'",d33_t); }',s)
        assert n==1,(site,n)
    p.write_text('#include "vita_timing.h"\n/* D33 audio stages */\n'+s)

p=root/"classes/balconytools/XML_CacheHandler.c";s=p.read_text()
if "D33 exact null sentinel" not in s:
    s,n=re.subn(r"meth_jl_String_contains\((teavm_local_\d+), TEAVM_GET_STRING\(173\)\)",r"meth_jl_String_equals(\1, TEAVM_GET_STRING(173))",s)
    assert n==8,n
    p.write_text("/* D33 exact null sentinel */\n"+s)

p=root/"classes/sprites/Sprites_Global_DATA.c";s=p.read_text()
if "D33 validated cache reuse" not in s:
    a="    if(d33_cache_reader_probe()) return INT32_C(0);"
    assert s.count(a)==1
    s=s.replace(a,"    /* D33 validated cache reuse */\n    extern int d33_cache_reuse(void);\n    if(d33_cache_reader_probe() || d33_cache_reuse()) return INT32_C(0);")
    p.write_text(s)
p=root/"classes/boot/Boot.c";s=p.read_text()
if "D33 fallback to original sprite build" not in s:
    a="                TEAVM_WITH_CALL_SITE_ID(1235, ((teavm_tmp_ptr_0 = TEAVM_WITH_CALL_SITE_ID(1236, teavm_nullCheck(teavm_local_1))), TEAVM_METHOD(teavm_tmp_ptr_0, ji_PrintStream_VT, virt_println_1)(teavm_tmp_ptr_0, teavm_local_2)));"
    assert s.count(a)==1
    s=s.replace(a,a+"""
                /* D33 fallback to original sprite build */
                extern void d33_cache_reuse_disable(void);
                d33_cache_reuse_disable();
                if(sfld_b_XML_CacheHandler_cachesList)
                    TEAVM_WITH_CALL_SITE_ID(1224,meth_ju_ArrayList_clear(sfld_b_XML_CacheHandler_cachesList));
                TEAVM_WITH_CALL_SITE_ID(1224,meth_s_Sprites_Global_DATA_computeDataAndBuildCaches_allInOneIfNeeded());
""")
    p.write_text('#include "../balconytools/XML_CacheHandler.h"\n#include "../java/util/ArrayList.h"\n'+s)
