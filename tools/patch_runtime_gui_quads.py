"""Fuse original scalar puts for pure GUI quads; retain exact fallback and flush order."""
import pathlib,re,sys
p=pathlib.Path(sys.argv[1])/"classes/gamedir/RenderDispatch.c"
s=p.read_text()
if "D33 native GUI quad writes" in s: sys.exit(0)
helper=r"""
#include "../java/nio/FloatBufferNative.h"
#include <string.h>
/* D33 native GUI quad writes: valid direct/native buffers only. */
static int d33_quad_room(void *ptr,int n) {
    if (!ptr || TEAVM_CLASS_OF(ptr)!=(TeaVM_Class*)&jn_FloatBufferNative_Cls) return 0;
    cls_jn_FloatBufferNative *f=ptr;
    cls_jn_Buffer *b=ptr;
    return !f->fld_readOnly && !f->fld_swap && f->fld_address &&
        b->fld_position>=0 && b->fld_limit>=b->fld_position &&
        b->fld_limit<=f->fld_capacity && b->fld_limit<=INT32_MAX/4 &&
        b->fld_limit-b->fld_position>=n;
}
static void d33_quad_write(void *ptr,const float *values,int n) {
    cls_jn_FloatBufferNative *f=ptr;
    cls_jn_Buffer *b=ptr;
    memcpy((char*)f->fld_address+4*b->fld_position,values,4*n);
    b->fld_position+=n;
}
"""
s=helper+s
names=["fastRenderGUIwithColor_0","fastRenderGUIwithColor","fastRenderGUI","fastRenderGUI_0","fastRenderGUI_variableVertexColors"]
for name in names:
 start=s.index("void meth_g_RenderDispatch_"+name+"(")
 end=s.index("\n}",start)+2
 body=s[start:end]
 # Only pure sequences of buffer puts, immediately followed by original draw increment.
 anchor=re.search(r"(?m)^    TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_initializeClass\(\(TeaVM_Class\*\) &g_RenderDispatch_Cls, &initclass_g_RenderDispatch\)\);\n",body)
 tail=re.search(r"(?m)^    TEAVM_GC_ROOT_RELEASE\(INT32_C\(0\)\);\n    TEAVM_WITH_CALL_SITE_ID\(\d+, meth_g_RenderDispatch_incrementDrawNumber_andCheckForRenderStartNeed\(\)\);",body)
 assert anchor and tail,name
 seq=body[anchor.end():tail.start()]
 pat=r"    (teavm_local_\d+) = (sfld_g_RenderDispatch_(?:verBuff|texBuff|colBuff));\n    TEAVM_GC_ROOT\(INT32_C\(0\), \1\);\n    TEAVM_WITH_CALL_SITE_ID\(\d+, \(\(teavm_tmp_ptr_0 = TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_nullCheck\(\1\)\)\), TEAVM_METHOD\(teavm_tmp_ptr_0, jn_FloatBuffer_VT, virt_put_1\)\(teavm_tmp_ptr_0, (.+)\)\)\);\n"
 matches=list(re.finditer(pat,seq))
 if "".join(m.group(0) for m in matches)!=seq:
  print("Skip non-pure sequence",name);continue
 buffers={}
 for m in matches:buffers.setdefault(m[2],[]).append(m[3])
 if sorted(map(len,buffers.values()))!=[8,8,16]:
  print("Skip unexpected vertex layout",name,list(map(len,buffers.values())));continue
 # Accept pure numeric expressions only, no reads or side effects.
 if any(not re.fullmatch(r"[a-zA-Z0-9_ ().+*/-]+",v) or re.search(r"\b(?!teavm_local_\d+\b|float\b)[A-Za-z_][A-Za-z_0-9]*\b",v) for vs in buffers.values() for v in vs):
  print("Skip nontrivial expressions",name);continue
 # Native addresses are distinct in original renderer. Guard aliasing of buffer objects.
 b=list(buffers)
 cond=" && ".join(f"d33_quad_room({k},{len(v)})" for k,v in buffers.items())+" && "+" && ".join(f"{b[i]}!={b[j]}" for i in range(len(b)) for j in range(i))
 code="    if ("+cond+") {\n"
 for k,v in buffers.items():
  code+="        const float values_"+k.split("_")[-1]+"[]={"+",".join(v)+"};\n"
  code+="        d33_quad_write("+k+",values_"+k.split("_")[-1]+","+str(len(v))+");\n"
 code+="    } else {\n"+seq+"    }\n"
 s=s[:start]+body[:anchor.end()]+code+body[tail.start():]+s[end:]
 print("Fused",name,"scalar writes",len(matches))
p.write_text(s)
