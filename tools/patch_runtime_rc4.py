"""RC4 grouped runtime acceleration; guarded bulk I/O, lossless gzip, selective compiler optimization."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
def patch(path,marker,fn):
    p=root/path;s=p.read_text()
    if marker not in s:p.write_text(fn(s))
def replace1(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b)
def buffered_output(s):
    helper=r"""
#include "BufferedOutputStream.h"
/* D33 RC4 buffered primitive output: retain original flush boundary and errors. */
static inline int d33_save_put(void *self,uint64_t value,int n){
    void *out=TEAVM_FIELD(self,cls_ji_FilterOutputStream,fld_out);
    if(!out || TEAVM_CLASS_OF(out)!=(TeaVM_Class*)&ji_BufferedOutputStream_Cls)return 0;
    cls_ji_BufferedOutputStream *b=out;
    TeaVM_Array *a=b->fld_buf;
    if(!a || b->fld_count<0 || b->fld_count>TEAVM_ARRAY_LENGTH(a) || n>=TEAVM_ARRAY_LENGTH(a)-b->fld_count)return 0;
    uint8_t *dst=(uint8_t*)TEAVM_ARRAY_DATA(a,int8_t)+b->fld_count;
    for(int i=0;i<n;i++)dst[i]=(uint8_t)(value>>(8*(n-i-1)));
    b->fld_count+=n;
    TEAVM_FIELD(self,cls_ji_DataOutputStream,fld_written)+=n;
    return 1;
}
"""
    # Place helper after original includes, so generated type declarations are visible.
    a=s.index("void meth_ji_DataOutputStream_")
    s=s[:a]+helper+s[a:]
    for name,n,t in [("writeShort",2,"int32_t"),("writeInt",4,"int32_t"),("writeLong",8,"int64_t")]:
        a=f"void meth_ji_DataOutputStream_{name}(void* teavm_this_, {t} teavm_local_1) {{"
        s=replace1(s,a,a+f"\n    if(d33_save_put(teavm_this_,(uint64_t)teavm_local_1,{n}))return;")
    return s
patch("classes/java/io/DataOutputStream.c","D33 RC4 buffered primitive output",buffered_output)
def buffered_input(s):
    a="int32_t meth_ji_DataInputStream_readToBuff(void* teavm_this_, int32_t teavm_local_1) {"
    b=r"""
    /* D33 RC4 buffered primitive input: refill and EOF still use original path. */
    void *in=TEAVM_FIELD(teavm_this_,cls_ji_FilterInputStream,fld_in);
    TeaVM_Array *dst=TEAVM_FIELD(teavm_this_,cls_ji_DataInputStream,fld_buff);
    if(in && TEAVM_CLASS_OF(in)==(TeaVM_Class*)&ji_BufferedInputStream_Cls && dst && teavm_local_1>0 && teavm_local_1<=TEAVM_ARRAY_LENGTH(dst)){
        cls_ji_BufferedInputStream *b=in;
        TeaVM_Array *src=b->fld_buf;
        if(src && b->fld_pos>=0 && b->fld_pos<=b->fld_count && b->fld_count<=TEAVM_ARRAY_LENGTH(src) && teavm_local_1<=b->fld_count-b->fld_pos){
            memmove(TEAVM_ARRAY_DATA(dst,int8_t),(char*)TEAVM_ARRAY_DATA(src,int8_t)+b->fld_pos,teavm_local_1);
            b->fld_pos+=teavm_local_1;
            return teavm_local_1;
        }
    }
"""
    return '#include "BufferedInputStream.h"\n#include <string.h>\n'+replace1(s,a,a+b)
patch("classes/java/io/DataInputStream.c","D33 RC4 buffered primitive input",buffered_input)
def native_crc(s):
    a="void meth_cjj_CRC32_update(void* teavm_this_, TeaVM_Array* teavm_local_1, int32_t teavm_local_2, int32_t teavm_local_3) {"
    b=r"""
    /* D33 RC4 native CRC32: identical polynomial and initial/final state. */
    extern uint32_t d33_crc32(uint32_t,const void*,uint32_t);
    if(teavm_local_1 && teavm_local_2>=0 && teavm_local_3>=0 && teavm_local_2<=TEAVM_ARRAY_LENGTH(teavm_local_1) && teavm_local_3<=TEAVM_ARRAY_LENGTH(teavm_local_1)-teavm_local_2){
        if(teavm_local_3)TEAVM_FIELD(teavm_this_,cls_cjj_CRC32,fld_v)=(int32_t)d33_crc32((uint32_t)TEAVM_FIELD(teavm_this_,cls_cjj_CRC32,fld_v),(const char*)TEAVM_ARRAY_DATA(teavm_local_1,int8_t)+teavm_local_2,teavm_local_3);
        return;
    }
"""
    return replace1(s,a,a+b)
patch("classes/com/jcraft/jzlib/CRC32.c","D33 RC4 native CRC32",native_crc)
def gzip(s):
    return replace1(s,"TEAVM_WITH_CALL_SITE_ID(258057, meth_juz_Deflater__init_(teavm_local_3, -INT32_C(1), INT32_C(1)));","/* D33 RC4 lossless gzip level 3 */\n    TEAVM_WITH_CALL_SITE_ID(258057, meth_juz_Deflater__init_(teavm_local_3, INT32_C(3), INT32_C(1)));")
patch("classes/java/util/zip/GZIPOutputStream.c","D33 RC4 lossless gzip level 3",gzip)
def channel(s):
    a="            teavm_local_2 = TEAVM_FIELD(teavm_this_, cls_di_VitaFileChannel, fld_handle);"
    b=r"""
            /* D33 RC4 direct channel read: skip intermediate heap byte array. */
            if(TEAVM_CLASS_OF(teavm_local_1)==(TeaVM_Class*)&jn_ByteBufferNative_Cls){
                cls_jn_ByteBufferNative *b=teavm_local_1;
                cls_jn_Buffer *p=teavm_local_1;
                if(!b->fld_readOnly && b->fld_address && p->fld_position>=0 && p->fld_limit>p->fld_position && p->fld_limit<=b->fld_capacity){
                    int n=p->fld_limit-p->fld_position;if(n>262144)n=262144;
                    teavm_local_7=d33_chan_read(TEAVM_FIELD(teavm_this_,cls_di_VitaFileChannel,fld_handle),(char*)b->fld_address+p->fld_position,n);
                    if(teavm_local_7>=-1 && teavm_local_7<=n){
                        if(teavm_local_7>0)p->fld_position+=teavm_local_7;
                        goto teavm_label_1;
                    }
                    goto d33_channel_error;
                }
            }
"""
    s=replace1(s,a,b+a)
    a="            TEAVM_GC_ROOT_RELEASE(INT32_C(0));\n            teavm_local_3 = TEAVM_WITH_CALL_SITE_ID(178004,"
    s=replace1(s,a,"        d33_channel_error:;\n"+a)
    return '#include "../../java/nio/ByteBufferNative.h"\n'+s
patch("classes/digital33/io/VitaFileChannel.c","D33 RC4 direct channel read",channel)
# Higher compiler optimization only on functions with no nonlocal exception catch,
# no fast-math, no reassociation, no strict aliasing or tail-call changes.
attr='__attribute__((optimize("O2","wrapv","no-strict-aliasing","no-delete-null-pointer-checks","no-optimize-sibling-calls","fp-contract=off"))) '
for path,prefix,names in [
("classes/gamedir/Lighting.c","meth_g_Lighting_",["pass1_and_CollectEffects","updateEffects","circleOfLight","circleOfLightNoColltest","light_Line","light_LineNOColltest","postProcessLights","postProcessLightsHQ","reset","playerIDLE_Light","npcIDLE_Light_AndVisibilityLogic"]),
("classes/gamedir/RenderWith_Legacy.c","meth_g_RenderWith_Legacy_",["layer0","layer1","render"]),
("classes/com/jcraft/jzlib/Deflate.c","meth_cjj_Deflate_",["deflate","longest_match","deflate_fast","deflate_slow","fill_window","compress_block","send_bits"]),
("classes/com/jcraft/jzlib/Inflate.c","meth_cjj_Inflate_",["inflate"]),
("classes/sprites/Sprites_Global_DATA.c","meth_s_Sprites_Global_DATA_",["buildDatas"]),
("classes/soundsys/Sound_DataBase.c","meth_s_Sound_DataBase_",["init"])
]:
    p=root/path;s=p.read_text()
    if "D33 RC4 selective O2" in s:continue
    done=[]
    for name in names:
        m=re.search(r"(?m)^(?:void|int32_t|int64_t|float|void\*) "+prefix+name+r"\([^\n]*\) \{",s)
        if not m:continue
        end=s.index("\n}",m.end())+2
        if "TEAVM_TRY" in s[m.start():end]:continue
        s=s[:m.start()]+attr+s[m.start():];done.append(name)
    if done:p.write_text("/* D33 RC4 selective O2 */\n"+s)
    print(path,done)
