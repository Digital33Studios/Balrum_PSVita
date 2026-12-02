"""TeaVM 0.14 runtime compatibility: harmless repeated sync flush and idempotent close."""
import pathlib,sys
base=pathlib.Path(sys.argv[1])/"classes/java/util/zip"
p=base/"Deflater.c"
s=p.read_text()
if "D33 redundant sync flush" not in s:
 needle="            switch (teavm_local_9) {\n                case 0:"
 assert s.count(needle)==1
 s=s.replace(needle,"""            /* D33 redundant sync flush: Z_BUF_ERROR with no input or progress is not fatal. */
            if (teavm_local_9 == -5 && teavm_local_4 == 2 &&
                ((cls_cjj_ZStream*)teavm_local_6)->fld_avail_in == 0 &&
                ((cls_cjj_ZStream*)teavm_local_6)->fld_total_in == teavm_local_7 &&
                ((cls_cjj_ZStream*)teavm_local_6)->fld_total_out == teavm_local_8) {
                TEAVM_RELEASE_STACK;
                return 0;
            }
"""+needle)
 p.write_text(s)
p=base/"DeflaterOutputStream.c"
s=p.read_text()
if "D33 idempotent close" not in s:
 needle="void meth_juz_DeflaterOutputStream_close(void* teavm_this_) {"
 assert s.count(needle)==1
 s=s.replace(needle,needle+"""
    /* D33 idempotent close: nested try-with-resources closes this stream twice. */
    if (!((cls_juz_Deflater*)TEAVM_FIELD(teavm_this_, cls_juz_DeflaterOutputStream, fld_def))->fld_impl) return;
""")
 p.write_text(s)
