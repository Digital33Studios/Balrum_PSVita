"""V1 release candidate: scope cached PCM file metadata to original sound database startup."""
import pathlib,sys
r=pathlib.Path(sys.argv[1])
p=r/"classes/soundsys/SoundSystem.c";s=p.read_text()
marker="D33 V1 PCM metadata scope"
if marker not in s:
 a="        TEAVM_WITH_CALL_SITE_ID(8602, meth_s_Sound_DataBase_init());"
 # preserve exact original call site irrespective of indent
 assert s.count("TEAVM_WITH_CALL_SITE_ID(8602, meth_s_Sound_DataBase_init());")==1
 s=s.replace("TEAVM_WITH_CALL_SITE_ID(8602, meth_s_Sound_DataBase_init());","""/* D33 V1 PCM metadata scope */
        extern void d33_pcm_db_begin(void);
        extern void d33_pcm_db_end(void);
        d33_pcm_db_begin();
        TEAVM_WITH_CALL_SITE_ID(8602, meth_s_Sound_DataBase_init());
        d33_pcm_db_end();""")
 p.write_text(s)
p=r/"classes/soundsys/Sound.c";s=p.read_text()
if "D33 V1 exact PCM path" not in s:
 a="    if (TEAVM_WITH_CALL_SITE_ID(90962, meth_jnf_Files_exists(teavm_local_4, teavm_local_6))) {"
 assert s.count(a)==1
 s=s.replace(a,"""    /* D33 V1 exact PCM path; metadata only, never bypass the real file read. */
    extern int32_t d33_pcm_db_size(const uint16_t*,int32_t);
    int32_t d33_size=-1;
    if(teavm_local_4&&TEAVM_CLASS_OF(teavm_local_4)==(TeaVM_Class*)&jnfi_DefaultPath_Cls){
        void *d33_path=TEAVM_FIELD(teavm_local_4,cls_jnfi_DefaultPath,fld_pathString);
        TeaVM_Array *d33_chars=d33_path?TEAVM_FIELD(d33_path,TeaVM_String,characters):NULL;
        if(d33_chars)d33_size=d33_pcm_db_size(TEAVM_ARRAY_DATA(d33_chars,uint16_t),TEAVM_ARRAY_LENGTH(d33_chars));
    }
    if (d33_size>=0 || TEAVM_WITH_CALL_SITE_ID(90962, meth_jnf_Files_exists(teavm_local_4, teavm_local_6))) {""")
 for n in (90971,90973):
  a=f"((int32_t) TEAVM_WITH_CALL_SITE_ID({n}, meth_jnf_Files_size(teavm_local_4)))"
  assert s.count(a)==1
  s=s.replace(a,f"(d33_size>=0?d33_size:{a})")
 p.write_text('#include "../java/nio/file/impl/DefaultPath.h"\n'+s)
