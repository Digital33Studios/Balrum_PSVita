#include "vorbis_bridge.h"
#include <vorbis/vorbisfile.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <stdio.h>
typedef struct {OggVorbis_File vf;unsigned char *bytes;size_t len,pos;int channels;} Stream;
static size_t read_cb(void *out,size_t sz,size_t n,void *ctx){
 Stream *s=ctx;if(!sz)return 0;
 size_t avail=(s->len-s->pos)/sz;if(n>avail)n=avail;
 memcpy(out,s->bytes+s->pos,n*sz);s->pos+=n*sz;return n;
}
static int seek_cb(void *ctx,ogg_int64_t off,int whence){
 Stream *s=ctx;ogg_int64_t p=whence==SEEK_SET?0:whence==SEEK_CUR?(ogg_int64_t)s->pos:whence==SEEK_END?(ogg_int64_t)s->len:-1;
 if(p<0||off< -p||off>(ogg_int64_t)s->len-p)return -1;s->pos=(size_t)(p+off);return 0;
}
static long tell_cb(void *ctx){return (long)((Stream*)ctx)->pos;}
int64_t d33_vorbis_open(void *data,int32_t len,void *meta){
 int32_t *m=meta;m[0]=0;m[1]=0;m[2]=0;m[3]=-1;
 if(len<=0)return 0;
 Stream *s=calloc(1,sizeof(*s));if(!s)return 0;
 s->bytes=malloc(len);if(!s->bytes){free(s);return 0;}
 memcpy(s->bytes,data,len);s->len=len;
 ov_callbacks cb={read_cb,seek_cb,NULL,tell_cb};
 int err=ov_open_callbacks(s,&s->vf,NULL,0,cb);
 if(err){m[3]=err;free(s->bytes);free(s);return 0;}
 vorbis_info *info=ov_info(&s->vf,-1);ogg_int64_t total=ov_pcm_total(&s->vf,-1);
 if(!info||total<0||total>INT_MAX||ov_streams(&s->vf)!=1||info->channels<1||info->channels>2){
  ov_clear(&s->vf);free(s->bytes);free(s);return 0;
 }
 s->channels=info->channels;m[0]=info->channels;m[1]=info->rate;m[2]=(int32_t)total;m[3]=0;
 return (int64_t)(uintptr_t)s;
}
int32_t d33_vorbis_read(int64_t h,int32_t channels,void *out,int32_t shorts){
 Stream *s=(Stream*)(uintptr_t)h;if(!s||channels!=s->channels||shorts<0)return -1;
 int32_t bytes=(shorts/channels)*channels*2,done=0,section=0;
 while(done<bytes){
  long n=ov_read(&s->vf,(char*)out+done,bytes-done,0,2,1,&section);
  if(n<0)return -2;if(n==0)break;done+=(int)n;
 }
 return done/(channels*2);
}
void d33_vorbis_close(int64_t h){Stream *s=(Stream*)(uintptr_t)h;if(s){ov_clear(&s->vf);free(s->bytes);free(s);}}
