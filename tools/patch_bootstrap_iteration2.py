import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/digital33/io/VitaFileChannel.c"
s=p.read_text()
sig="int32_t meth_di_VitaFileChannel_read(void* teavm_this_, void* teavm_local_1) {"
if "d33_channel_read_chunk" not in s:
 assert s.count(sig)==1
 s=s.replace(sig,"static int32_t d33_channel_read_chunk(void* teavm_this_, void* teavm_local_1) {")
 needle="int64_t meth_di_VitaFileChannel_position("
 i=s.index(needle)
 s=s[:i]+'''int32_t meth_di_VitaFileChannel_read(void* self, void* buffer) {
    int32_t total=0;
    do {
        int32_t n=d33_channel_read_chunk(self,buffer);
        if(n<=0)return total?total:n;
        total+=n;
    } while(meth_jn_Buffer_hasRemaining(buffer));
    return total;
}
'''+s[i:]
 p.write_text(s)
p=root/"file.c";s=p.read_text()
old="return (int32_t) fwrite(data + offset, 1, size, handle);"
if old in s:
 s=s.replace(old,"int32_t n=(int32_t) fwrite(data + offset, 1, size, handle); fflush(handle); return n;")
 p.write_text(s)
p=root/"classes/digital33/VitaGameMain.c";s=p.read_text()
if "d33_failure_text" not in s:
 old="TEAVM_WITH_CALL_SITE_ID(863, TEAVM_METHOD(teavm_local_3, jl_Throwable_VT, virt_printStackTrace)(teavm_local_3));"
 assert old in s
 s="#include <stdio.h>\n#include <stdlib.h>\n"+s.replace(old,'''void *d33_failure_message=meth_jl_Throwable_toString(teavm_local_3);
            char *d33_failure_text=teavm_stringToC(d33_failure_message);
            FILE *d33_failure_log=fopen("ux0:data/Balrum_Game_Runtime.log","ab");
            if(d33_failure_log){fprintf(d33_failure_log,"FATAL: %s\\n",d33_failure_text?d33_failure_text:"unknown");fclose(d33_failure_log);}
            free(d33_failure_text);
            '''+old)
 p.write_text(s)
