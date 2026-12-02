"""Guarded ground-renderer scalar writes and remaining pure RGB lookup reuse.
Cache-reader verification is test-only: production window returns false.
"""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/gamedir/RenderWith_Legacy.c";s=p.read_text()
if "D33 ground buffer fast path" not in s:
    a=s.index("void meth_g_RenderWith_Legacy_layer0(")
    b=s.index("\n}",a)+2
    body=s[a:b]
    old="TEAVM_METHOD(teavm_tmp_ptr_0, jn_FloatBuffer_VT, virt_put_1)(teavm_tmp_ptr_0, "
    n=body.count(old);assert n==80,n
    body=body.replace(old,"d33_ground_put(teavm_tmp_ptr_0, ")
    helper=r"""
#include "../java/nio/FloatBufferNative.h"
#include "../java/nio/FloatBuffer.h"
#include <string.h>
/* D33 ground buffer fast path: same checked native path as RenderDispatch. */
static inline void *d33_ground_put(void *ptr,float value){
    if(ptr && TEAVM_CLASS_OF(ptr)==(TeaVM_Class*)&jn_FloatBufferNative_Cls){
        cls_jn_FloatBufferNative *f=ptr;cls_jn_Buffer *b=ptr;
        if(!f->fld_readOnly&&!f->fld_swap&&f->fld_address&&b->fld_position>=0&&
            b->fld_position<b->fld_limit&&b->fld_limit<=f->fld_capacity&&b->fld_limit<=INT32_MAX/4){
            memcpy((char*)f->fld_address+4*b->fld_position,&value,4);
            b->fld_position++;return ptr;
        }
    }
    return TEAVM_METHOD(ptr, jn_FloatBuffer_VT, virt_put_1)(ptr,value);
}
"""
    s=helper+s[:a]+body+s[b:]
    p.write_text(s);print("Ground scalar sites:",n)
p=root/"classes/gamedir/Lighting.c";s=p.read_text()
if "D33 additional RGB reuse" not in s:
    # Unlike earlier pass, RHS accumulator can differ from destination.
    pat=r"(?m)^(?P<indent> +)(?P<a>teavm_local_\d+) = (?P<arr>sfld_g_Globals_light(?:PreRender|ForRender));\n"
    pat+=r"(?P=indent)TEAVM_GC_ROOT\(INT32_C\((?P<root>\d+)\), (?P=a)\);\n"
    pat+=r"(?P=indent)(?P=a) = TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_nullCheck\((?P=a)\)\);\n"
    pat+=r"(?P=indent)(?P<i>teavm_local_\d+) = TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_check(?:Bounds|UpperBound)\((?P=i), (?P=a)\)\);\n"
    pat+=r"(?P=indent)(?P<o>teavm_local_\d+) = TEAVM_ARRAY_AT\((?P=a), void\*, (?P=i)\);\n"
    pat+=r"(?P=indent)TEAVM_GC_ROOT\(INT32_C\((?P=root)\), (?P=o)\);\n"
    pat+=r"(?P=indent)(?P<dst>teavm_local_\d+) = \((?P<src>teavm_local_\d+) \+ TEAVM_FIELD\(TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_nullCheck\((?P=o)\)\), cls_o_Light, fld_(?P<c>[RGB])\)\);\n"
    matches=list(re.finditer(pat,s));edits=[]
    for x,y,z in zip(matches,matches[1:],matches[2:]):
        if x.end()!=y.start() or y.end()!=z.start() or [x["c"],y["c"],z["c"]]!=["R","G","B"]:continue
        if any(x[k]!=y[k] or x[k]!=z[k] for k in ("indent","a","arr","root","i","o")):continue
        if len({x["dst"],y["dst"],z["dst"]})!=3:continue
        if any(m["dst"] in (x["a"],x["i"],x["o"]) for m in (x,y,z)):continue
        edits.append((y.start(),z.end(),"".join(f'{m["indent"]}{m["dst"]} = ({m["src"]} + TEAVM_FIELD({m["o"]}, cls_o_Light, fld_{m["c"]}));\n' for m in (y,z))))
    for a,b,c in reversed(edits):s=s[:a]+c+s[b:]
    p.write_text("/* D33 additional RGB reuse */\n"+s)
    print("Additional RGB triples:",len(edits))
p=root/"classes/sprites/Sprites_Global_DATA.c";s=p.read_text()
if "D33 isolated cache reader probe" not in s:
    a="int32_t meth_s_Sprites_Global_DATA_computeDataAndBuildCaches_allInOneIfNeeded() {"
    assert s.count(a)==1
    s=s.replace(a,a+'\n    /* D33 isolated cache reader probe */\n    extern int d33_cache_reader_probe(void);\n    if(d33_cache_reader_probe()) return INT32_C(0);')
    a='TEAVM_WITH_CALL_SITE_ID(14306, meth_b_XML_CacheHandler_readAllCaches(TEAVM_GET_STRING(719)));'
    assert s.count(a)==1
    s=s.replace(a,a+'\n    extern int d33_cache_reader_probe(void);\n    if(d33_cache_reader_probe()) {\n        uint32_t stamp=d33_perf_clock();\n        TEAVM_WITH_CALL_SITE_ID(14306, meth_b_XML_CacheHandler_writeOutAllCaches(TEAVM_GET_STRING(719)));\n        d33_perf_event("sprite cache probe rewrite",stamp);\n    }')
    p.write_text(s)
