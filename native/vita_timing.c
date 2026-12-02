#include "vita_timing.h"
#include <psp2/kernel/threadmgr.h>
#include <psp2/kernel/processmgr.h>
#include <psp2/io/fcntl.h>
#include <stdio.h>
#include <string.h>
void d33_delay_us(int32_t us){if(us>0)sceKernelDelayThread(us);}
/* Low-frequency native sampler independent of the game loop. No per-frame I/O. */
static const char *perf_phase="startup";
static uint32_t perf_ticks,perf_frames,perf_overruns;
static uint32_t perf_sim_us,perf_render_us,perf_present_us;
static int perf_started;
#define D33_DETAIL_N 16
static uint32_t detail_attempts[D33_DETAIL_N],detail_us[D33_DETAIL_N],detail_n[D33_DETAIL_N];
static const char *detail_names[D33_DETAIL_N]={"load","dispatch","gui_input","lighting","npc","weather","environment","textures","walk","input","layer0","layer1","gui_render","quicksave","autosave","manualsave"};
uint32_t d33_perf_detail_begin(unsigned slot){
 if(slot>=D33_DETAIL_N)return 0;
 if(slot!=0 && slot<13 && (++detail_attempts[slot]&7u))return 0;
 return d33_perf_clock();
}
void d33_perf_detail_end(unsigned slot,uint32_t stamp){
 if(!stamp||slot>=D33_DETAIL_N)return;
 __atomic_add_fetch(&detail_us[slot],d33_perf_clock()-stamp,__ATOMIC_RELAXED);
 __atomic_add_fetch(&detail_n[slot],1,__ATOMIC_RELAXED);
}
void d33_perf_mark(const char *phase){__atomic_store_n(&perf_phase,phase,__ATOMIC_RELAXED);}
const char *d33_perf_current_phase(void){return __atomic_load_n(&perf_phase,__ATOMIC_RELAXED);}
void d33_perf_event(const char *label,uint32_t start){
 uint32_t elapsed=d33_perf_clock()-start;
 char line[160];int n=snprintf(line,sizeof(line),"%u us duration=%u %s\n",d33_perf_clock(),elapsed,label);
 if(n>0&&n<(int)sizeof(line)){int f=sceIoOpen("ux0:data/Balrum_Loading.log",SCE_O_WRONLY|SCE_O_CREAT|SCE_O_APPEND,0666);if(f>=0){sceIoWrite(f,line,n);sceIoClose(f);}}
}
void d33_perf_tick(void){__atomic_add_fetch(&perf_ticks,1,__ATOMIC_RELAXED);}
void d33_perf_present(void){__atomic_add_fetch(&perf_frames,1,__ATOMIC_RELAXED);}
void d33_perf_overrun(void){__atomic_add_fetch(&perf_overruns,1,__ATOMIC_RELAXED);}
uint32_t d33_perf_clock(void){return (uint32_t)sceKernelGetProcessTimeWide();}
void d33_perf_work(uint32_t simulation,uint32_t rendering,uint32_t presentation){
 __atomic_add_fetch(&perf_sim_us,simulation,__ATOMIC_RELAXED);
 __atomic_add_fetch(&perf_render_us,rendering,__ATOMIC_RELAXED);
 __atomic_add_fetch(&perf_present_us,presentation,__ATOMIC_RELAXED);
}
static void perf_write(const char *s,int n,int truncate){
 int f=sceIoOpen("ux0:data/Balrum_Performance.log",SCE_O_WRONLY|SCE_O_CREAT|(truncate?SCE_O_TRUNC:SCE_O_APPEND),0666);
 if(f>=0){sceIoWrite(f,s,n);sceIoClose(f);}
}
static int perf_worker(SceSize argc,void *arg){
 (void)argc;(void)arg;
 uint32_t prev_ticks=0,prev_frames=0,prev_over=0,prev_sim=0,prev_render=0,prev_present=0;
 uint32_t prev_detail_us[D33_DETAIL_N]={0},prev_detail_n[D33_DETAIL_N]={0};
 uint64_t prev=sceKernelGetProcessTimeWide();
 for(;;){
  sceKernelDelayThread(2000000);
  uint64_t now=sceKernelGetProcessTimeWide();
  uint32_t ticks=__atomic_load_n(&perf_ticks,__ATOMIC_RELAXED);
  uint32_t frames=__atomic_load_n(&perf_frames,__ATOMIC_RELAXED);
  uint32_t over=__atomic_load_n(&perf_overruns,__ATOMIC_RELAXED);
  const char *phase=__atomic_load_n(&perf_phase,__ATOMIC_RELAXED);
  uint32_t sim=__atomic_load_n(&perf_sim_us,__ATOMIC_RELAXED),render=__atomic_load_n(&perf_render_us,__ATOMIC_RELAXED),present=__atomic_load_n(&perf_present_us,__ATOMIC_RELAXED);
  char buf[384];int n=snprintf(buf,sizeof(buf),"%llu us interval=%llu phase=%s frames=%u (+%u) ticks=%u (+%u) backlog_caps=%u (+%u) sim_us=%u render_us=%u present_poll_us=%u\n",(unsigned long long)now,(unsigned long long)(now-prev),phase,frames,frames-prev_frames,ticks,ticks-prev_ticks,over,over-prev_over,sim-prev_sim,render-prev_render,present-prev_present);
  if(n>0&&n<(int)sizeof(buf))perf_write(buf,n,0);
  char detail[640];int pos=snprintf(detail,sizeof(detail),"detail %llu us sample_us/count",(unsigned long long)now);
  for(unsigned i=0;i<D33_DETAIL_N;i++){
   uint32_t u=__atomic_load_n(&detail_us[i],__ATOMIC_RELAXED), c=__atomic_load_n(&detail_n[i],__ATOMIC_RELAXED);
   int len=snprintf(detail+pos,sizeof(detail)-pos," %s=%u/%u",detail_names[i],u-prev_detail_us[i],c-prev_detail_n[i]);
   if(len<0||len>=(int)(sizeof(detail)-pos-1))break;
   pos+=len;prev_detail_us[i]=u;prev_detail_n[i]=c;
  }
  if(pos>0&&pos<(int)sizeof(detail)-1){detail[pos++]='\n';perf_write(detail,pos,0);}
  prev=now;prev_ticks=ticks;prev_frames=frames;prev_over=over;prev_sim=sim;prev_render=render;prev_present=present;
 }
 return 0;
}
void d33_perf_start(void){
 if(perf_started)return;perf_started=1;
 const char *banner="V1.0-RC performance sampler; aggregate loop times plus sampled subcalls (1/8 except load and save every call)\n";
 perf_write(banner,strlen(banner),1);
 SceUID t=sceKernelCreateThread("BalrumPerf",perf_worker,0x10000100,0x10000,0,0,NULL);
 int rc=t<0?t:sceKernelStartThread(t,0,NULL);
 char buf[80];int n=snprintf(buf,sizeof(buf),"sampler thread=%d start=%d\n",(int)t,rc);
 if(n>0&&n<(int)sizeof(buf))perf_write(buf,n,0);
}
