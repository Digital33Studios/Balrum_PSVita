"""TeaVM 0.17 C-only fast path. Use the same native FloatBuffer address as getImpl.
Native copies immediately into owned stream storage; Java buffer state is not changed.
Unknown implementations, byte-swapped views and invalid bounds use the original Java path.
"""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"classes/digital33/gl/FixedGL.c"
s=p.read_text()
if "D33 native buffer fast path" not in s:
 needle='void meth_dg_FixedGL_upload(int32_t teavm_local_1, int32_t teavm_local_2, int32_t teavm_local_3, int32_t teavm_local_4, void* teavm_local_5) {'
 assert s.count(needle)==1
 s=s.replace('#include "FixedGL.h"','#include "FixedGL.h"\n#include "../../java/nio/FloatBufferNative.h"\nuint64_t d33_fast_uploads,d33_fast_upload_bytes;',1)
 s=s.replace(needle,needle+'''
    /* D33 native buffer fast path: no Java allocation or buffer mutation. */
    if (teavm_local_5 != NULL &&
        teavm_isSupertypeOf((TeaVM_Class*)&jn_FloatBufferNative_Cls, TEAVM_CLASS_OF(teavm_local_5))) {
        cls_jn_FloatBufferNative *buf=(cls_jn_FloatBufferNative*)teavm_local_5;
        cls_jn_Buffer *b=(cls_jn_Buffer*)buf;
        if (!buf->fld_swap && buf->fld_address && b->fld_position>=0 &&
            b->fld_limit>=b->fld_position && b->fld_limit<=buf->fld_capacity &&
            b->fld_limit<=INT32_MAX/4) {
            int32_t n=b->fld_limit-b->fld_position;
            void *ptr=TEAVM_ADDRESS_ADD(buf->fld_address, b->fld_position*4);
            if (d33_fixed_pointer(teavm_local_1,teavm_local_2,teavm_local_3,teavm_local_4,ptr,n)==0) {
                d33_fast_uploads++; d33_fast_upload_bytes+=(uint64_t)n*4;
                return;
            }
        }
    }
''')
 p.write_text(s)
