from pathlib import Path
import json, shutil, re
r=Path.cwd(); b=r/"build";out=b/"standalone-data-build";out.mkdir(exist_ok=False)
manifest=json.loads((r/"manifest.json").read_text())
checks=[n for n in manifest["files"] if not n.startswith(("files/cache/","files/editor/"))]+manifest["maps"]
(out/"required_data.h").write_text("static const char *const required_data[]={\n"+",\n".join(json.dumps(n) for n in checks)+"\n};\n")
g=b/"game-bootstrap-c"
file=(g/"file.c").read_text()
old='    const char *prefix=resource?"app0:/":"ux0:data/Balrum/";'
assert old in file
file=file.replace(old,'    const char *prefix="ux0:data/Balrum/";\n    if(!strncmp(p,"app0:",5)){char *q=p+5;while(*q==\'/\')q++;if(!strncmp(q,"files/",6)||!strcmp(q,"files"))p=q;}')
(out/"file-external.c").write_text(file)
cache=(r/"native/cache_seed.c").read_text()
cache=cache.replace('#include "cache_seed.h"','#include "cache_seed.h"\n#include "required_data.h"\n#include <psp2/message_dialog.h>\n#include <vitaGL.h>\n#include <psp2/kernel/threadmgr.h>')
start=cache.index("int d33_cache_seed(void){")
end=cache.index("const char *d33_cache_read_path",start)
cache=cache[:start]+'''static int data_failure(const char *missing){
 FILE *log=fopen("ux0:data/Balrum_Game_Runtime.log","ab");
 if(log){fprintf(log,"EXTERNAL DATA MISSING: %s\\n",missing);fclose(log);}
 char msg[512];snprintf(msg,sizeof(msg),"BALRUM game data is missing or incomplete.\\nRun Prepare_Balrum_Data on your PC and copy the Balrum folder to ux0:data/.\\nMissing: %.160s",missing);
 vglInitExtended(8*1024*1024,960,544,0,SCE_GXM_MULTISAMPLE_NONE);
 SceMsgDialogUserMessageParam user={0};user.buttonType=SCE_MSG_DIALOG_BUTTON_TYPE_OK;user.msg=msg;
 SceMsgDialogParam param;sceMsgDialogParamInit(&param);param.mode=SCE_MSG_DIALOG_MODE_USER_MSG;param.userMsgParam=&user;
 if(sceMsgDialogInit(&param)>=0){
   for(unsigned i=0;i<3600&&sceMsgDialogGetStatus()!=SCE_COMMON_DIALOG_STATUS_FINISHED;i++){
     glClearColor(0.05f,0.05f,0.05f,1);glClear(GL_COLOR_BUFFER_BIT);vglSwapBuffers(GL_TRUE);sceKernelDelayThread(16000);
   }
   if(sceMsgDialogGetStatus()==SCE_COMMON_DIALOG_STATUS_FINISHED)sceMsgDialogTerm();
 }
 return 0;
}
int d33_cache_seed(void){
 d33_perf_start();d33_perf_mark("external data preflight");
 if(!exists("ux0:data/Balrum/data-ready-v1"))return data_failure("data-ready-v1");
 for(unsigned i=0;i<sizeof(required_data)/sizeof(required_data[0]);i++){
    char p[512];SceIoStat st;snprintf(p,sizeof(p),"ux0:data/Balrum/%s",required_data[i]);
    if(sceIoGetstat(p,&st)<0||!SCE_S_ISREG(st.st_mode)||st.st_size<=0)return data_failure(required_data[i]);
 }
 if(!is_dir(CACHE_DATA))return data_failure("files/cache");
 if(!exists(SEED_CONFIG)){
    unsigned char *buf=malloc(256*1024);if(!buf)return 0;
    int ok=copy_file("app0:/d33/default-config.xml",SEED_CONFIG,buf);free(buf);
    if(!ok)return data_failure("config_new.xml");
 }
 FILE *log=fopen("ux0:data/Balrum_Game_Runtime.log","ab");
 if(log){fprintf(log,"EXTERNAL DATA READY\\n");fclose(log);}
 d33_perf_mark("external data ready");return 1;
}
'''+cache[end:]
cache=cache.replace('if(strncmp(p,"files/cache/",12))return path;','if(strncmp(p,"files/",6))return path;')
(out/"cache_seed_external.c").write_text(cache)
print("Standalone source generated")

shutil.copy2(out/"file-external.c",g/"file.c")
# Use an alternative native input bridge, leaving original source/binaries unchanged.
s=(r/"native/vita_window.c").read_text()
s=s.replace('#include "vita_buttons.h"','#include "vita_buttons_v2.h"')
s=s.replace('static D33Buttons d33_buttons;','static D33NewButtons d33_buttons;\nstatic D33Stick right_stick;')
start=s.index("int32_t d33_window_map_buttons(")
end=s.index("int32_t d33_window_text_edit",start)
s=s[:start]+'''int32_t d33_window_map_buttons(int32_t raw){
 const uint32_t chord=D33_L|D33_R;
 if(ime_open||ime_release){
   if(!ime_open&&!raw)ime_release=0;
   d33_buttons=(D33NewButtons){0};return 0;
 }
 if((raw&chord)==chord&&ime_field_frame&&ime_frame-ime_field_frame<=2){
   ime_request=1;ime_release=1;d33_buttons=(D33NewButtons){0};return 0;
 }
 return (int32_t)d33_new_step(&d33_buttons,(uint32_t)raw,d33_perf_clock());
}
'''+s[end:]
s=s.replace('d33_buttons=(D33Buttons){0};','d33_buttons=(D33NewButtons){0};right_stick=(D33Stick){0};')
s=s.replace('out[0]=pad.buttons;','uint32_t right_dir=0;\n if(n)right_dir=d33_stick_sample(&right_stick,pad.buttons,pad.rx,pad.ry);\n else right_stick=(D33Stick){0};\n out[0]=pad.buttons|right_dir;')
assert 'D33Buttons' not in s
(r/"native/vita_window_controls_v2.c").write_text(s)
# Remap existing virtual key bits and add three new edge callbacks.
s=(g/"classes/digital33/glfw/GLFW.c").read_text()
old='INT32_C(33554432), INT32_C(32)))'
assert s.count(old)==1
s=s.replace(old,'INT32_C(33554432), INT32_C(81)))')
needle='        TEAVM_WITH_CALL_SITE_ID(30700, meth_dg_GLFW_keyEdge(sfld_dg_GLFW_lastButtons, teavm_local_1, INT32_C(67108864), INT32_C(294)));'
assert s.count(needle)==1
s=s.replace(needle,needle+''.join(f'\n        TEAVM_WITH_CALL_SITE_ID(30700, meth_dg_GLFW_keyEdge(sfld_dg_GLFW_lastButtons, teavm_local_1, INT32_C({mask}), INT32_C({key})));' for mask,key in [(1<<27,298),(1<<28,266),(1<<29,267),(2,327),(4,329),(1024,321),(2048,323)]))

(g/"classes/digital33/glfw/GLFW.c").write_text(s)
labels={87:"RS Up",83:"RS Down",68:"RS Right",65:"RS Left",73:"L+D-Down",74:"L+D-Right",80:"L+D-Left",67:"L+D-Up",66:"L+RS Down",77:"L+RS Up",82:"L+RS Right",79:"L+RS Left",294:"L+Start",298:"L+Select",69:"L+Cross",266:"D-Up (tap)",267:"D-Down (tap)",258:"L (tap)",81:"R (tap)",256:"Triangle",257:"Start"}
# Keep the original logical key and scancode intact, alter only the displayed font string.
strings=(g/"strings.c").read_text()
n=int(re.search(r'teavm_stringPool\[(\d+)\] =',strings)[1])
entries=list(labels.values())+["No Vita key"]
strings=strings.replace(f"teavm_stringPool[{n}] =",f"teavm_stringPool[{n+len(entries)}] =",1).replace(f"i < {n};",f"i < {n+len(entries)};",1)
def hashj(s):
 h=0
 for c in s:h=(31*h+ord(c))&0xffffffff
 return h if h<2**31 else h-2**32
end=strings.index("\n};")
prefix=strings[:end]
prefix=re.sub(r'(\)) (// D33 independent credit #\d+)$',r'\1, \2',prefix)
assert prefix.endswith(f"#"+str(n-1))
strings=prefix+"\n"+",\n".join(f'    TEAVM_STRING({len(v)}, {hashj(v)},u"{v}")' for v in entries)+strings[end:]
(g/"strings-controls-v2.c").write_text(strings)
s=(g/"classes/guisystem/buttoncontrol/ControlObject.c").read_text()
old='        TEAVM_WITH_CALL_SITE_ID(157935,'
i=s.index(old)
# Root slots already contain the font and original keyName. Static pool entries are permanent.
code='''        /* Vita display only: preserve original keyboard and scancode binding. */
        int32_t d33_display_code=TEAVM_FIELD(teavm_this_, cls_gb_ControlObject, fld_code);
        switch(d33_display_code){
'''+''.join(f'            case {key}: teavm_local_5=TEAVM_GET_STRING({n+j});break;\n' for j,key in enumerate(labels))+f'            default: teavm_local_5=TEAVM_GET_STRING({n+len(entries)-1});break;\n        }}\n        TEAVM_GC_ROOT(INT32_C(1), teavm_local_5);\n'
s=s[:i]+code+s[i:]
(g/"classes/guisystem/buttoncontrol/ControlObject-controls-v2.c").write_text(s)

shutil.copy2(g/"strings-controls-v2.c",g/"strings.c")
shutil.copy2(g/"classes/guisystem/buttoncontrol/ControlObject-controls-v2.c",g/"classes/guisystem/buttoncontrol/ControlObject.c")
