#include "native_files.h"
#include <stdio.h>
#include <limits.h>
extern const char *d33_cache_read_path(const char *,char *,unsigned) __attribute__((weak));
static const char *resolve(void *path,char *buf,unsigned size){return d33_cache_read_path?d33_cache_read_path(path,buf,size):path;}
int32_t d33_file_size(void *path){
    char buf[512];FILE *f=fopen(resolve(path,buf,sizeof(buf)),"rb");if(!f)return -1;
    if(fseek(f,0,SEEK_END)!=0){fclose(f);return -2;}
    long n=ftell(f);fclose(f);
    return n<0||n>INT32_MAX?-3:(int32_t)n;
}
int32_t d33_file_read(void *path,void *buffer,int32_t len){
    if(len<0)return -1;
    char buf[512];FILE *f=fopen(resolve(path,buf,sizeof(buf)),"rb");if(!f)return -1;
    size_t n=fread(buffer,1,(size_t)len,f);fclose(f);return (int32_t)n;
}

/* Vita paths use slash separators, not Windows drive-letter semantics. */
__attribute__((weak)) int32_t teavm_file_isWindows(void){return 0;}
