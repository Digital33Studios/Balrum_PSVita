"""Preserve primitive stream bytes and original error path; profile sprite rebuild substeps."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/java/io/DataOutputStream.c";s=p.read_text()
if "D33 checked primitive stores" not in s:
    for name,n in [("writeShort",2),("writeInt",4),("writeLong",8)]:
        start=s.index("void meth_ji_DataOutputStream_"+name+"(")
        end=s.index("\n}",start)+2
        body=s[start:end]
        a="    TEAVM_ALLOC_STACK(INT32_C(2));\n"
        i=body.index(a)+len(a)
        b=re.search(r"(?m)^    teavm_local_\d+ = TEAVM_FIELD\(teavm_this_, cls_ji_FilterOutputStream, fld_out\);",body)
        assert b,name
        seq=body[i:b.start()]
        stores=re.findall(r"TEAVM_ARRAY_AT\(teavm_local_2, int8_t, TEAVM_WITH_CALL_SITE_ID\(\d+, teavm_checkUpperBound\(INT32_C\((\d+)\), teavm_local_2\)\)\) = teavm_local_\d+;",seq)
        assert stores==list(map(str,range(n))),(name,stores)
        code="    teavm_local_2 = TEAVM_FIELD(teavm_this_, cls_ji_DataOutputStream, fld_buff);\n"
        code+=f"    if(teavm_local_2 && TEAVM_ARRAY_LENGTH(teavm_local_2)>={n}) {{\n"
        code+="        TEAVM_GC_ROOT(INT32_C(0), teavm_local_2);\n        TEAVM_GC_ROOT_RELEASE(INT32_C(1));\n"
        for j in range(n):
            typ="uint64_t" if n==8 else "uint32_t"
            code+=f"        TEAVM_ARRAY_AT(teavm_local_2,int8_t,{j}) = (int8_t)((({typ})teavm_local_1 >> {8*(n-1-j)}) & 255u);\n"
        code+="    } else {\n"+seq+"    }\n"
        s=s[:start]+body[:i]+code+body[b.start():]+s[end:]
    p.write_text("/* D33 checked primitive stores */\n"+s)
p=root/"classes/java/io/DataInputStream.c";s=p.read_text()
if "D33 checked primitive read" not in s:
    start=s.index("int32_t meth_ji_DataInputStream_readInt(")
    a="        teavm_local_1 = TEAVM_FIELD(teavm_this_, cls_ji_DataInputStream, fld_buff);"
    i=s.index(a,start)+len(a)
    code="""
        if(teavm_local_1 && TEAVM_ARRAY_LENGTH(teavm_local_1)>=4){
            uint32_t v=0;
            for(int j=0;j<4;j++)v=(v<<8)|(uint8_t)TEAVM_ARRAY_AT(teavm_local_1,int8_t,j);
            TEAVM_RELEASE_STACK;
            return (int32_t)v;
        }
"""
    s=s[:i]+code+s[i:]
    p.write_text("/* D33 checked primitive read */\n"+s)
p=root/"classes/sprites/Sprites_Global_DATA.c";s=p.read_text()
if "D33 sprite rebuild subphases" not in s:
    for site,label in [(14288,"sprite build"),(14289,"sprite inject"),(14290,"sprite cache write"),(14305,"sprite cache inject"),(14306,"sprite cache read")]:
        pat=rf"(?m)^([ ]*)(TEAVM_WITH_CALL_SITE_ID\({site},[^\n]+;)$"
        s,n=re.subn(pat,lambda m:m[1]+'{ d33_perf_mark("'+label+'");uint32_t d33_t=d33_perf_clock();\n'+m[0]+'\n'+m[1]+'  d33_perf_event("'+label+'",d33_t); }',s)
        assert n==1,(site,n)
    p.write_text('#include "vita_timing.h"\n/* D33 sprite rebuild subphases */\n'+s)
