#include "channel_bridge.h"
#include <psp2/io/fcntl.h>
#include <stdint.h>
#include <stdio.h>
extern const char *d33_cache_read_path(const char *,char *,unsigned) __attribute__((weak));
/* Vita descriptors are nonnegative; encode fd+1 so zero means unopened. */
static int fd(int64_t h){return (int)(h-1);}
int64_t d33_chan_open(void *path){char resolved[512];const char *p=(const char*)path;if(d33_cache_read_path)p=d33_cache_read_path(p,resolved,sizeof(resolved));int f=sceIoOpen(p,SCE_O_RDONLY,0);return f<0?0:(int64_t)f+1;}
int32_t d33_chan_close(int64_t h){return sceIoClose(fd(h));}
int32_t d33_chan_read(int64_t h,void *dst,int32_t len){int n=sceIoRead(fd(h),dst,len);return n<0?-2:n==0?-1:n;}
int64_t d33_chan_position(int64_t h){return sceIoLseek(fd(h),0,SCE_SEEK_CUR);}
int32_t d33_chan_seek(int64_t h,int64_t pos){return sceIoLseek(fd(h),pos,SCE_SEEK_SET)<0?-1:0;}
int64_t d33_chan_size(int64_t h){
    int64_t p=d33_chan_position(h);if(p<0)return -1;
    int64_t n=sceIoLseek(fd(h),0,SCE_SEEK_END);
    if(d33_chan_seek(h,p)!=0)return -1;return n;
}

#include <zlib.h>
uint32_t d33_crc32(uint32_t initial,const void* bytes,uint32_t len){return (uint32_t)crc32(initial,bytes,len);}
