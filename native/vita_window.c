#include "vita_window.h"
#include "vita_timing.h"
#include <vitaGL.h>
#include <psp2/ctrl.h>
#include <psp2/touch.h>
#include <psp2/display.h>
#include <psp2/ime_dialog.h>
#include <string.h>
#include "vita_buttons.h"
#include "vita_cursor_filter.h"
#include "vita_text_buffer.h"
#ifdef D33_RC_DIAG
#include <psp2/kernel/processmgr.h>
#include <psp2/io/fcntl.h>
static uint64_t rc_present_last,rc_present_sum,rc_present_max;
static uint32_t rc_present_count,rc_present_slow,rc_present_bins[201];
static void rc_present_reset(void){rc_present_last=rc_present_sum=rc_present_max=0;rc_present_count=rc_present_slow=0;memset(rc_present_bins,0,sizeof(rc_present_bins));}
static void rc_present_tick(void){
 uint64_t now=sceKernelGetProcessTimeWide();
 if(rc_present_last){uint64_t us=now-rc_present_last;rc_present_count++;rc_present_sum+=us;if(us>rc_present_max)rc_present_max=us;if(us>33333)rc_present_slow++;unsigned ms=(unsigned)(us/1000);rc_present_bins[ms>200?200:ms]++;}
 rc_present_last=now;
}
#endif
static D33Buttons d33_buttons;
static int ime_open,ime_request,ime_release,ime_result;
#ifdef D33_IME_TEST
static int ime_diag_rc,ime_diag_result,ime_diag_button,ime_diag_length,ime_diag_edit;
#endif
static unsigned ime_frame,ime_field_frame,ime_result_frame;
static uint32_t ime_token;
static uint16_t ime_initial[SCE_IME_DIALOG_MAX_TEXT_LENGTH+1],ime_text[SCE_IME_DIALOG_MAX_TEXT_LENGTH+1];
static const uint16_t ime_title[]={'B','a','l','r','u','m',' ','t','e','x','t',0};
static void ime_update(void){
 if(ime_open&&sceImeDialogGetStatus()==SCE_COMMON_DIALOG_STATUS_FINISHED){
  SceImeDialogResult r={0};
  int rc=sceImeDialogGetResult(&r);
  ime_result=rc>=0&&r.result==0&&r.button==SCE_IME_DIALOG_BUTTON_ENTER;
  ime_result_frame=ime_frame;
#ifdef D33_IME_TEST
  ime_diag_rc=rc;ime_diag_result=r.result;ime_diag_button=r.button;ime_diag_length=0;ime_diag_edit=-999;
  while(ime_diag_length<SCE_IME_DIALOG_MAX_TEXT_LENGTH&&ime_text[ime_diag_length])ime_diag_length++;
#endif
  sceImeDialogTerm();ime_open=0;ime_release=1;
 }
}
int32_t d33_window_map_buttons(int32_t raw){
 const uint32_t chord=1u|0x100u|0x200u;
 if(ime_open||ime_release){if(!ime_open&&!raw)ime_release=0;return (int32_t)d33_buttons_step(&d33_buttons,0);}
 if((raw&chord)==chord&&ime_field_frame&&ime_frame-ime_field_frame<=2){
  ime_request=1;ime_release=1;d33_buttons.used=1;return (int32_t)d33_buttons_step(&d33_buttons,0);
 }
 return (int32_t)d33_buttons_step(&d33_buttons,(uint32_t)raw);
}
int32_t d33_window_text_edit(uint32_t token,uint16_t *text,int32_t length,int32_t capacity,void *const *glyphs,int32_t glyph_count){
 ime_field_frame=ime_frame;
 if(ime_open)return -2;
 if(ime_result){
  /* A different field must not consume the result. TeaVM may relocate
   * the original field during a modal session; token is its stable identity. */
  if(token!=ime_token)return -1;
  ime_result=0;
  int n=0;while(n<SCE_IME_DIALOG_MAX_TEXT_LENGTH&&ime_text[n])n++;
  int edited=d33_text_replace(text,capacity,ime_text,n,glyphs,glyph_count);
#ifdef D33_IME_TEST
  ime_diag_edit=edited;
#endif
  return edited;
 }
 if(!ime_request)return -1;
 ime_request=0;
 if(!text||capacity<1||length<0||length>capacity)return -1;
 int cap=capacity>SCE_IME_DIALOG_MAX_TEXT_LENGTH?SCE_IME_DIALOG_MAX_TEXT_LENGTH:capacity;
 if(length>cap)return -1;
 memset(ime_initial,0,sizeof(ime_initial));memset(ime_text,0,sizeof(ime_text));
 memcpy(ime_initial,text,length*sizeof(uint16_t));
 SceImeDialogParam param;
 sceImeDialogParamInit(&param);
 param.supportedLanguages=SCE_IME_LANGUAGE_ENGLISH;
 param.type=SCE_IME_TYPE_BASIC_LATIN;
 param.dialogMode=SCE_IME_DIALOG_DIALOG_MODE_WITH_CANCEL;
 param.title=ime_title;param.maxTextLength=cap;
 param.initialText=ime_initial;param.inputTextBuffer=ime_text;
 if(sceImeDialogInit(&param)<0)return -1;
 ime_token=token;ime_open=1;return -2;
}
int32_t d33_window_init(void){
 d33_buttons=(D33Buttons){0};
 ime_open=ime_request=ime_release=ime_result=0;ime_frame=1;ime_field_frame=0;ime_result_frame=0;
 sceCtrlSetSamplingMode(SCE_CTRL_MODE_ANALOG);
 sceTouchSetSamplingState(SCE_TOUCH_PORT_FRONT,SCE_TOUCH_SAMPLING_STATE_START);
 return 0;
}
int32_t d33_window_context(void){
 d33_perf_mark("vitaGL context initialization");
 vglInitExtended(8*1024*1024,960,544,0,SCE_GXM_MULTISAMPLE_NONE);
 d33_perf_mark("vitaGL context initialized");
 return glGetString(GL_RENDERER)?0:1;
}
void d33_window_present(int32_t vsync){const char *phase=d33_perf_current_phase();uint32_t start=d33_perf_clock();d33_perf_mark("vitaGL swap");vglWaitVblankStart(vsync?GL_TRUE:GL_FALSE);vglSwapBuffers(ime_open?GL_TRUE:GL_FALSE);d33_perf_mark(phase);d33_perf_present();if(d33_perf_clock()-start>100000)d33_perf_event("slow vitaGL swap",start);
#ifdef D33_RC_DIAG
 rc_present_tick();
#endif
}
int32_t d33_window_poll(void *output){
 int32_t *out=output;SceCtrlData pad={0};SceTouchData touch={0};
 int n=sceCtrlPeekBufferPositive(0,&pad,1);
 if(n<0)return n;
 ++ime_frame;ime_update();
 if(ime_request&&ime_frame-ime_field_frame>2)ime_request=0;
 if(ime_result&&ime_frame-ime_result_frame>120)ime_result=0;
 out[0]=pad.buttons;out[1]=n?d33_cursor_filter_axis(pad.lx):128;out[2]=n?d33_cursor_filter_axis(pad.ly):128;
 int t=sceTouchPeek(SCE_TOUCH_PORT_FRONT,&touch,1);
 out[3]=t>0&&touch.reportNum>0;
 out[4]=out[3]?touch.report[0].x*960/1920:0;
 out[5]=out[3]?touch.report[0].y*544/1088:0;
 if(ime_open||ime_release){out[1]=out[2]=128;out[3]=out[4]=out[5]=0;}
 return 0;
}

/* Probe is available only in test-wrapper links; production cannot enable it. */
int d33_cache_reader_probe(void){
#ifdef D33_RC_DIAG
    int fd=sceIoOpen("ux0:data/d33-cache-reader-probe.marker",SCE_O_RDONLY,0);
    if(fd>=0){sceIoClose(fd);return 1;}
#endif
    return 0;
}
/* Accept only the verified Balrum 1.7/Vita sprite-cache bytes.
 * This is an integrity/version gate, not a security boundary. */
#include <psp2/io/fcntl.h>
#include <stdint.h>
static int d33_reuse_disabled;
void d33_cache_reuse_disable(void){d33_reuse_disabled=1;}
int d33_cache_reuse(void){
    if(d33_reuse_disabled)return 0;
    /* RC5 restores original texture IDs before reading the validated cache.
     * Opt-out remains available for diagnostic comparison. */
    int opt=sceIoOpen("ux0:data/d33-disable-cache-reuse.marker",SCE_O_RDONLY,0);
    if(opt>=0){sceIoClose(opt);return 0;}
    uint32_t stamp=d33_perf_clock();
    int fd=sceIoOpen("ux0:data/Balrum/files/cache/spritedata/xml_allinonecache.chc",SCE_O_RDONLY,0);
    if(fd<0)return 0;
    unsigned char buf[4096]; uint64_t h=UINT64_C(14695981039346656037);
    unsigned total=0;int n;
    while((n=sceIoRead(fd,buf,sizeof(buf)))>0){
        total+=(unsigned)n;if(total>1559419u)break;
        for(int i=0;i<n;i++){h^=buf[i];h*=UINT64_C(1099511628211);}
    }
    sceIoClose(fd);
    int ok=n==0&&total==1559419u&&h==UINT64_C(17285247257044719683);
    d33_perf_event(ok?"sprite cache fingerprint accepted":"sprite cache fingerprint rejected",stamp);
    return ok;
}