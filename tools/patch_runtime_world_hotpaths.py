"""Reuse one checked light object for consecutive RGB reads, and fast-path native scalar renderer writes."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/gamedir/Lighting.c";s=p.read_text()
if "D33 checked RGB reuse" not in s:
    # Match only identical array/index/object/root triples with no intervening calls
    # except pure successful checks; preserve first lookup, last local state and RGB arithmetic order.
    rx=re.compile(r"(?m)^(?P<indent> +)(?P<a>teavm_local_\d+) = (?P<arr>sfld_g_Globals_light(?:PreRender|ForRender));\n"
      r"(?P=indent)TEAVM_GC_ROOT\(INT32_C\((?P<root>\d+)\), (?P=a)\);\n"
      r"(?P=indent)(?P=a) = TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_nullCheck\((?P=a)\)\);\n"
      r"(?P=indent)(?P<i>teavm_local_\d+) = TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_check(?:Bounds|UpperBound)\((?P=i), (?P=a)\)\);\n"
      r"(?P=indent)(?P<o>teavm_local_\d+) = TEAVM_ARRAY_AT\((?P=a), void\*, (?P=i)\);\n"
      r"(?P=indent)TEAVM_GC_ROOT\(INT32_C\((?P=root)\), (?P=o)\);\n"
      r"(?P=indent)(?P<dst>teavm_local_\d+) = \((?P=dst) \+ TEAVM_FIELD\(TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_nullCheck\((?P=o)\)\), cls_o_Light, fld_(?P<c>[RGB])\)\);\n")
    matches=list(rx.finditer(s)); replacements=[]
    keys=("indent","a","arr","root","i","o")
    for x,y,z in zip(matches,matches[1:],matches[2:]):
        if x.end()!=y.start() or y.end()!=z.start():continue
        if [x["c"],y["c"],z["c"]]!=["R","G","B"]:continue
        if any(x[k]!=y[k] or x[k]!=z[k] for k in keys):continue
        if len({x["dst"],y["dst"],z["dst"]})!=3:continue
        # all arrays/indices/pointers are unchanged after the successful first checked lookup.
        lines=[]
        for m in (y,z):
            lines.append(f'{m["indent"]}{m["dst"]} = ({m["dst"]} + TEAVM_FIELD({m["o"]}, cls_o_Light, fld_{m["c"]}));\n')
        replacements.append((y.start(),z.end(),"".join(lines)))
    assert len(replacements)>=8,len(replacements)
    for a,b,c in reversed(replacements):s=s[:a]+c+s[b:]
    p.write_text("/* D33 checked RGB reuse */\n"+s)
    print("RGB triples:",len(replacements),"redundant checked lookups removed:",len(replacements)*2)
p=root/"classes/gamedir/RenderDispatch.c";s=p.read_text()
if "D33 native scalar renderer writes" not in s:
    a="static void d33_quad_write(void *ptr,const float *values,int n) {"
    assert s.count(a)==1
    end=s.index("\n}",s.index(a))+2
    # Keep null checking/callsite wrappers at the caller and the original virtual fallback.
    helper="""
#include "../java/nio/FloatBuffer.h"
/* D33 native scalar renderer writes */
static inline void *d33_renderer_put(void *ptr,float value) {
    if(d33_quad_room(ptr,1)) {
        d33_quad_write(ptr,&value,1);
        return ptr;
    }
    return TEAVM_METHOD(ptr, jn_FloatBuffer_VT, virt_put_1)(ptr,value);
}
"""
    s=s[:end]+helper+s[end:]
    old="TEAVM_METHOD(teavm_tmp_ptr_0, jn_FloatBuffer_VT, virt_put_1)(teavm_tmp_ptr_0, "
    n=s.count(old);assert n>100,n
    s=s.replace(old,"d33_renderer_put(teavm_tmp_ptr_0, ")
    p.write_text(s)
    print("Guarded scalar render sites:",n)
