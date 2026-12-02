#include "cache_seed.h"
#include "vita_timing.h"
#include <psp2/io/fcntl.h>
#include <psp2/io/stat.h>
#include <psp2/io/dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define CACHE_DATA "ux0:data/Balrum/files/cache"
#define SEED_MARKER "ux0:data/Balrum/cache-seed-v1"
#define SEED_CONFIG "ux0:data/Balrum/config_new.xml"
static int is_dir(const char *p) { SceIoStat st; return sceIoGetstat(p,&st)>=0 && SCE_S_ISDIR(st.st_mode); }
static int exists(const char *p) { SceIoStat st; return sceIoGetstat(p,&st)>=0; }
static int mkdir_ok(const char *p) { return sceIoMkdir(p,0777)>=0||is_dir(p); }
static int copy_file(const char *src,const char *dst,unsigned char *buf){
 char tmp[512]; if(snprintf(tmp,sizeof(tmp),"%s.d33tmp",dst)>=(int)sizeof(tmp))return 0;
 int in=sceIoOpen(src,SCE_O_RDONLY,0);if(in<0)return 0;
 int out=sceIoOpen(tmp,SCE_O_WRONLY|SCE_O_CREAT|SCE_O_TRUNC,0666);
 if(out<0){sceIoClose(in);return 0;}
 int ok=1;
 for(;;){
   int n=sceIoRead(in,buf,256*1024);if(n<0){ok=0;break;}if(n==0)break;
   int k=0;while(k<n){int m=sceIoWrite(out,buf+k,n-k);if(m<=0){ok=0;break;}k+=m;}if(!ok)break;
 }
 if(sceIoClose(out)<0)ok=0;sceIoClose(in);
 if(ok){if(exists(dst)&&sceIoRemove(dst)<0)ok=0;if(ok&&sceIoRename(tmp,dst)<0)ok=0;}
 if(!ok)sceIoRemove(tmp);return ok;
}
static int copy_tree(const char *src,const char *dst,unsigned char *buf){
 if(!mkdir_ok(dst))return 0;
 int d=sceIoDopen(src);if(d<0)return 0;
 SceIoDirent ent;int n,ok=1;
 while(memset(&ent,0,sizeof(ent)),(n=sceIoDread(d,&ent))>0){
   if(!strcmp(ent.d_name,".")||!strcmp(ent.d_name,".."))continue;
   char a[512],b[512];if(snprintf(a,sizeof(a),"%s/%s",src,ent.d_name)>=(int)sizeof(a)||snprintf(b,sizeof(b),"%s/%s",dst,ent.d_name)>=(int)sizeof(b)){ok=0;break;}
   ok=SCE_S_ISDIR(ent.d_stat.st_mode)?copy_tree(a,b,buf):copy_file(a,b,buf);if(!ok)break;
 }
 if(n<0)ok=0;sceIoDclose(d);return ok;
}
int d33_cache_seed(void){
 d33_perf_start();d33_perf_mark("cache seed");
 FILE *log=fopen("ux0:data/Balrum_Game_Runtime.log","ab");
 if(log){fprintf(log,"CACHE: checking seed\n");fclose(log);}
 unsigned char *buf=malloc(256*1024);if(!buf)return 0;
 int ok=1;
 if(!exists(SEED_CONFIG))ok=copy_file("app0:/d33/default-config.xml",SEED_CONFIG,buf);
 if(ok&&!exists(SEED_MARKER)){
   ok=copy_tree("app0:/files/cache",CACHE_DATA,buf);
   if(ok){int fd=sceIoOpen(SEED_MARKER,SCE_O_WRONLY|SCE_O_CREAT|SCE_O_TRUNC,0666);if(fd<0)ok=0;else{if(sceIoWrite(fd,"1",1)!=1)ok=0;sceIoClose(fd);if(!ok)sceIoRemove(SEED_MARKER);}}
 }
 free(buf);d33_perf_mark("cache seed finished");
 log=fopen("ux0:data/Balrum_Game_Runtime.log","ab");if(log){fprintf(log,"CACHE: seed %s\n",ok?"ready":"failed");fclose(log);}
 return ok;
}
const char *d33_cache_read_path(const char *path,char *out,unsigned size){
 const char *p=path;if(strncmp(p,"app0:",5))return path;p+=5;while(*p=='/')p++;
 if(strncmp(p,"files/cache/",12))return path;
 if(snprintf(out,size,"ux0:data/Balrum/%s",p)>=(int)size)return path;
 return out;
}

/* RC5: positive-only, startup-scoped inventory; unknown names use original Java
 * existence checks and original decoding. No audio bytes or sound IDs changed. */
static char d33_pcm_names[512][128];
static unsigned d33_pcm_count,d33_pcm_hits;
static int32_t d33_pcm_sizes[512];
static int d33_pcm_db_active;
static uint32_t d33_pcm_stamp;
static int d33_pcm_ascii(char *out,unsigned cap,const uint16_t *in,int32_t n){
    if(!in||n<=0||(unsigned)n>=cap)return 0;
    for(int i=0;i<n;i++){if(in[i]<32||in[i]>126)return 0;out[i]=(char)in[i];}
    out[n]=0;return 1;
}
void d33_pcm_snapshot_begin(const uint16_t *dir,int32_t len){
    d33_pcm_count=d33_pcm_hits=0;d33_pcm_stamp=d33_perf_clock();
    char path[160];
    if(!d33_pcm_ascii(path,sizeof(path),dir,len))return;
    const char *normalized=path;while(*normalized=='/')normalized++;
    if(!strcmp(normalized,"files/cache/sounds"))strcpy(path,"ux0:data/Balrum/files/cache/sounds");
    else if(strcmp(path,"ux0:data/Balrum/files/cache/sounds")&&strcmp(path,"ux0:/data/Balrum/files/cache/sounds"))return;
    int fd=sceIoDopen(path);if(fd<0)return;
    SceIoDirent e;int n;
    while(memset(&e,0,sizeof(e)),(n=sceIoDread(fd,&e))>0){
        if(!SCE_S_ISREG(e.d_stat.st_mode))continue;
        size_t l=strnlen(e.d_name,sizeof(e.d_name));
        if(!l||l>=sizeof(d33_pcm_names[0]))continue;
        if(d33_pcm_count>=512){d33_pcm_count=0;break;}
        d33_pcm_sizes[d33_pcm_count]=(e.d_stat.st_size>0&&e.d_stat.st_size<=INT32_MAX)?(int32_t)e.d_stat.st_size:-1;
        memcpy(d33_pcm_names[d33_pcm_count++],e.d_name,l+1);
    }
    sceIoDclose(fd);if(n<0)d33_pcm_count=0;
}
int d33_pcm_snapshot_has(const uint16_t *name,int32_t len){
    char key[128];if(!d33_pcm_count||!d33_pcm_ascii(key,sizeof(key),name,len)||strchr(key,'/')||strchr(key,'\\')||!strcmp(key,".")||!strcmp(key,".."))return 0;
    for(unsigned i=0;i<d33_pcm_count;i++)if(!strcmp(key,d33_pcm_names[i])){++d33_pcm_hits;return 1;}
    return 0;
}
void d33_pcm_snapshot_end(void){
    char label[80];snprintf(label,sizeof(label),"audio PCM snapshot entries=%u hits=%u",d33_pcm_count,d33_pcm_hits);
    d33_perf_event(label,d33_pcm_stamp);d33_pcm_count=0;
}
/* Separate fresh snapshot after PCM checklist/repair has finished. */
void d33_pcm_db_begin(void){
    static const uint16_t dir[]={47,102,105,108,101,115,47,99,97,99,104,101,47,115,111,117,110,100,115};
    d33_pcm_snapshot_begin(dir,sizeof(dir)/sizeof(dir[0]));
    d33_pcm_db_active=1;
}
int32_t d33_pcm_db_size(const uint16_t *path,int32_t len){
    char key[192];
    if(!d33_pcm_db_active||!d33_pcm_count||!d33_pcm_ascii(key,sizeof(key),path,len))return -1;
    const char *p=key;while(*p=='/')p++;
    static const char prefix[]="files/cache/sounds/";
    if(strncmp(p,prefix,sizeof(prefix)-1))return -1;
    p+=sizeof(prefix)-1;
    if(!*p||strchr(p,'/')||strchr(p,92)||!strcmp(p,".")||!strcmp(p,".."))return -1;
    for(unsigned i=0;i<d33_pcm_count;i++)if(!strcmp(p,d33_pcm_names[i])&&d33_pcm_sizes[i]>0){
        ++d33_pcm_hits;return d33_pcm_sizes[i];
    }
    return -1;
}
void d33_pcm_db_end(void){
    char label[88];snprintf(label,sizeof(label),"audio DB metadata entries=%u hits=%u",d33_pcm_count,d33_pcm_hits);
    d33_perf_event(label,d33_pcm_stamp);
    d33_pcm_db_active=0;d33_pcm_count=0;
}