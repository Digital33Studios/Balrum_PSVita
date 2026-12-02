#include "fixed_gl.h"
#include <vitaGL.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include "png_bridge.h"
#include "digital33_splash_data.h"
#ifdef D33_RC_DIAG
#include <psp2/kernel/processmgr.h>
#include <psp2/io/fcntl.h>
#include <stdarg.h>
static int maptrace_enabled=-1;
static uint32_t maptrace_seq, maptrace_bound;
static uint64_t maptrace_bytes;
static struct {uint32_t id,bytes;} maptrace_tex[4096];
static int maptrace_on(void){
 if(maptrace_enabled<0){int f=sceIoOpen("ux0:data/d33-maptrace.marker",SCE_O_RDONLY,0);maptrace_enabled=f>=0;if(f>=0)sceIoClose(f);}
 return maptrace_enabled;
}
static void maptrace(const char *fmt,...){
 if(!maptrace_on())return;
 char buf[320];int n=snprintf(buf,sizeof(buf),"%llu %u ",(unsigned long long)sceKernelGetProcessTimeWide(),++maptrace_seq);
 va_list a;va_start(a,fmt);int m=vsnprintf(buf+n,sizeof(buf)-n-2,fmt,a);va_end(a);
 if(m<0)return;n+=m;if(n>sizeof(buf)-2)n=sizeof(buf)-2;buf[n++]='\n';
 int f=sceIoOpen("ux0:data/Balrum_Map_Native_Trace.log",SCE_O_WRONLY|SCE_O_CREAT|SCE_O_APPEND,0666);
 if(f>=0){sceIoWrite(f,buf,n);sceIoClose(f);}
}
static void maptrace_texture(uint32_t id,uint32_t bytes){
 if(!maptrace_on()||!id)return;
 int empty=-1;
 for(int i=0;i<4096;i++){if(maptrace_tex[i].id==id){maptrace_bytes-=maptrace_tex[i].bytes;maptrace_bytes+=bytes;maptrace_tex[i].bytes=bytes;if(!bytes)maptrace_tex[i].id=0;return;}if(!maptrace_tex[i].id&&empty<0)empty=i;}
 if(bytes&&empty>=0){maptrace_tex[empty].id=id;maptrace_tex[empty].bytes=bytes;maptrace_bytes+=bytes;}
}
#endif
/* Embedded exact user PNG, only resident for the first logo. */
static GLuint d33_logo_texture;
static int d33_logo_state;
#ifdef D33_RC_DIAG
int d33_splash_phase(void){return d33_logo_state;}
#endif
int32_t d33_splash_texture(void){
 if(d33_logo_state)return d33_logo_state==1?(int32_t)d33_logo_texture:0;
 d33_logo_state=2;
 int32_t meta[4]={0};
 void *pixels=d33_png_decode((void*)d33_splash_png,sizeof(d33_splash_png),4,meta);
 if(!pixels)return 0;
 if(meta[0]==960&&meta[1]==544){
  glGenTextures(1,&d33_logo_texture);
  if(d33_logo_texture){
   glBindTexture(GL_TEXTURE_2D,d33_logo_texture);
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
   glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
   glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,960,544,0,GL_RGBA,GL_UNSIGNED_BYTE,pixels);
   d33_logo_state=1;
   printf("D33 SPLASH BEGIN\n");
  }
 }
 d33_png_free(pixels);
 return d33_logo_state==1?(int32_t)d33_logo_texture:0;
}
int32_t d33_splash_finish(void){
 if(d33_logo_state!=1)return 0;
 glDeleteTextures(1,&d33_logo_texture);
 d33_logo_texture=0;d33_logo_state=2;
 printf("D33 SPLASH END; BALCONY BEGIN\n");
 return 1;
}
static float *streams[3];
static size_t allocated[3];
static int lengths[3],sizes[3],bridgeError;
static int drawCount;
void d33_fixed_glDisableClientState(int32_t a0){glDisableClientState(a0);}
void d33_fixed_glEnableClientState(int32_t a0){glEnableClientState(a0);}
void d33_fixed_glLoadIdentity(void){glLoadIdentity();}
void d33_fixed_glMatrixMode(int32_t a0){glMatrixMode(a0);}
void d33_fixed_glOrtho(double a0,double a1,double a2,double a3,double a4,double a5){glOrtho(a0,a1,a2,a3,a4,a5);}
void d33_fixed_glTexEnvi(int32_t a0,int32_t a1,int32_t a2){glTexEnvi(a0,a1,a2);}
void d33_fixed_glTranslatef(float a0,float a1,float a2){glTranslatef(a0,a1,a2);}
void d33_fixed_glBindTexture(int32_t a0,int32_t a1){glBindTexture(a0,a1);
#ifdef D33_RC_DIAG
 maptrace_bound=a1;
#endif
}
void d33_fixed_glBlendFunc(int32_t a0,int32_t a1){glBlendFunc(a0,a1);}
void d33_fixed_glClear(int32_t a0){glClear(a0);}
void d33_fixed_glClearColor(float a0,float a1,float a2,float a3){glClearColor(a0,a1,a2,a3);}
void d33_fixed_glDepthMask(int8_t a0){glDepthMask(a0);}
void d33_fixed_glDisable(int32_t a0){glDisable(a0);}
void d33_fixed_glEnable(int32_t a0){glEnable(a0);}
void d33_fixed_glFinish(void){glFinish();}
void d33_fixed_glFlush(void){glFlush();}
int32_t d33_fixed_glGetError(void){return glGetError();}
void d33_fixed_glReadBuffer(int32_t a0){glReadBuffer(a0);}
void d33_fixed_glTexParameteri(int32_t a0,int32_t a1,int32_t a2){glTexParameteri(a0,a1,a2);}
void d33_fixed_glViewport(int32_t a0,int32_t a1,int32_t a2,int32_t a3){glViewport(a0,a1,a2,a3);}
void d33_fixed_glActiveTexture(int32_t a0){glActiveTexture(a0);}
void d33_fixed_glBlendFuncSeparate(int32_t a0,int32_t a1,int32_t a2,int32_t a3){glBlendFuncSeparate(a0,a1,a2,a3);}
int32_t d33_fixed_gen_texture(void){GLuint t=0;
#ifdef D33_RC_DIAG
 maptrace("GEN begin");
#endif
 glGenTextures(1,&t);
#ifdef D33_RC_DIAG
 maptrace("GEN end id=%u",t);
#endif
 return (int32_t)t;}
void d33_fixed_delete_texture(int32_t t){GLuint id=t;
#ifdef D33_RC_DIAG
 maptrace("DELETE begin id=%u tracked_bytes=%llu",id,(unsigned long long)maptrace_bytes);
#endif
 glDeleteTextures(1,&id);
#ifdef D33_RC_DIAG
 maptrace_texture(id,0);maptrace("DELETE end id=%u tracked_bytes=%llu",id,(unsigned long long)maptrace_bytes);
#endif
}
int32_t d33_fixed_get_int(int32_t name){GLint v=0;glGetIntegerv(name,&v);return v;}
void *d33_fixed_get_string(int32_t name){return (void*)glGetString(name);}
int32_t d33_fixed_pointer(int32_t slot,int32_t size,int32_t type,int32_t stride,void *a,int32_t n){
    if(slot<0||slot>2||n<0||type!=GL_FLOAT||stride!=0||size!=(slot==1?4:2))return 1;
    size_t bytes=(size_t)n*sizeof(float);
    if(bytes>allocated[slot]){float *p=realloc(streams[slot],bytes);if(!p)return 2;streams[slot]=p;allocated[slot]=bytes;}
    if(bytes)memcpy(streams[slot],a,bytes);
    lengths[slot]=n;sizes[slot]=size;
    if(slot==0)glVertexPointer(size,type,stride,streams[slot]);
    if(slot==1)glColorPointer(size,type,stride,streams[slot]);
    if(slot==2)glTexCoordPointer(size,type,stride,streams[slot]);
    return 0;
}
int32_t d33_fixed_draw(int32_t mode,int32_t first,int32_t count){
    if(first<0||count<0)return 1;
    for(int i=0;i<3;i++)if(sizes[i]==0||(int64_t)first+count>lengths[i]/sizes[i])return 2;
    glDrawArrays(mode,first,count);drawCount++;return 0;
}
int d33_fixed_draw_count(void){return drawCount;}
void d33_fixed_tex_image(int32_t target,int32_t level,int32_t internal,int32_t w,int32_t h,int32_t border,int32_t format,int32_t type,void *p){
#ifdef D33_RC_DIAG
 maptrace("IMAGE begin id=%u %dx%d level=%d format=%x type=%x ptr=%p tracked_bytes=%llu",maptrace_bound,w,h,level,format,type,p,(unsigned long long)maptrace_bytes);
#endif
 glTexImage2D(target,level,internal,w,h,border,format,type,p);
#ifdef D33_RC_DIAG
 if(level==0&&w>0&&h>0&&w<=4096&&h<=4096)maptrace_texture(maptrace_bound,(uint32_t)w*h*4);
 maptrace("IMAGE end id=%u tracked_bytes=%llu",maptrace_bound,(unsigned long long)maptrace_bytes);
#endif
}
void d33_fixed_tex_sub(int32_t target,int32_t level,int32_t x,int32_t y,int32_t w,int32_t h,int32_t format,int32_t type,void *p){
#ifdef D33_RC_DIAG
 maptrace("SUB begin id=%u %dx%d offset=%d,%d ptr=%p",maptrace_bound,w,h,x,y,p);
#endif
 glTexSubImage2D(target,level,x,y,w,h,format,type,p);
#ifdef D33_RC_DIAG
 maptrace("SUB end id=%u",maptrace_bound);
#endif
}
