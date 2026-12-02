#pragma once
/* Save-only write transaction. Avoid relying on truncate on the emulator.
 * Old destination remains intact until successful close. Never use for app0 files.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <errno.h>
#include <vita_timing.h>
typedef struct D33SaveWrite {
 FILE *file;
 char *dest,*temp,*backup;
 char *buffer;
 int failed;
 struct D33SaveWrite *next;
} D33SaveWrite;
static D33SaveWrite *d33_writes;
static int d33_path_exists(const char *p){struct stat st;return stat(p,&st)==0;}
static int d33_save_path(const char *p){
 return p&&(!strncmp(p,"ux0:data/Balrum/files/saves/",sizeof("ux0:data/Balrum/files/saves/")-1)||!strcmp(p,"ux0:data/Balrum/config_new.xml")||!strcmp(p,"ux0:data/Balrum/files/cache/spritedata/xml_allinonecache.chc"));
}
static char *d33_append(const char *p,const char *suffix){
 size_t n=strlen(p)+strlen(suffix)+1;char *s=malloc(n);if(s)snprintf(s,n,"%s%s",p,suffix);return s;
}
static int d33_restore_backup(const char *dest,const char *backup){
 if(d33_path_exists(backup)&&!d33_path_exists(dest))return rename(backup,dest)==0;
 return 1;
}
static void d33_recover_save(const char *dest){
 if(!d33_save_path(dest))return;
 char *bak=d33_append(dest,".d33backup");
 if(bak){d33_restore_backup(dest,bak);free(bak);}
}
static void d33_free_write(D33SaveWrite *w){free(w->buffer);free(w->dest);free(w->temp);free(w->backup);free(w);}
static FILE *d33_open_save(const char *dest){
 D33SaveWrite *w=calloc(1,sizeof(*w));if(!w)return NULL;
 w->dest=strdup(dest);w->temp=d33_append(dest,".d33writing");w->backup=d33_append(dest,".d33backup");
 if(!w->dest||!w->temp||!w->backup){d33_free_write(w);return NULL;}
 for(D33SaveWrite *p=d33_writes;p;p=p->next)if(!strcmp(p->dest,dest)){d33_free_write(w);return NULL;}
 if(!d33_restore_backup(dest,w->backup)){d33_free_write(w);return NULL;}
 if(d33_path_exists(w->temp)&&remove(w->temp)!=0){d33_free_write(w);return NULL;}
 w->file=fopen(w->temp,"wb");
 if(!w->file){d33_free_write(w);return NULL;}
 /* Keep one 32 KiB buffer per staged writer until fclose completes.
  * Explicit flush and transactional close still check errors. */
 w->buffer=malloc(32768);
 if(w->buffer&&setvbuf(w->file,w->buffer,_IOFBF,32768)!=0){free(w->buffer);w->buffer=NULL;}
 w->next=d33_writes;d33_writes=w;return w->file;
}
static D33SaveWrite *d33_find_write(FILE *file){
 for(D33SaveWrite *w=d33_writes;w;w=w->next)if(w->file==file)return w;
 return NULL;
}
static void d33_write_failed(FILE *file){D33SaveWrite *w=d33_find_write(file);if(w)w->failed=1;}
/* Only skip a config replacement after exact byte comparison of two complete
 * bounded files. Any error falls back to the existing transaction. */
static int d33_config_equal(const char *a,const char *b){
 struct stat sa,sb;
 if(stat(a,&sa)||stat(b,&sb)||sa.st_size!=sb.st_size||sa.st_size<=0||sa.st_size>65536)return 0;
 FILE *fa=fopen(a,"rb"),*fb=fopen(b,"rb");
 int same=fa&&fb;
 if(same){
  unsigned char x[1024],y[1024];size_t left=(size_t)sa.st_size;
  while(left){size_t n=left>sizeof(x)?sizeof(x):left;
   if(fread(x,1,n,fa)!=n||fread(y,1,n,fb)!=n||memcmp(x,y,n)){same=0;break;}
   left-=n;
  }
  if(same&&(fgetc(fa)!=EOF||fgetc(fb)!=EOF||ferror(fa)||ferror(fb)))same=0;
 }
 if(fa&&fclose(fa))same=0;if(fb&&fclose(fb))same=0;
 return same;
}
/* Return -1 for ordinary handles so the original close path remains in use. */
static int d33_close_save(FILE *file){
 D33SaveWrite **link=&d33_writes;
 while(*link&&(*link)->file!=file)link=&(*link)->next;
 if(!*link)return -1;
 D33SaveWrite *w=*link;*link=w->next;
 int config=!strcmp(w->dest,"ux0:data/Balrum/config_new.xml");
 uint32_t stamp=config?d33_perf_clock():0,stage=stamp;
 int ok=!w->failed&&!ferror(file);
 if(fflush(file)!=0)ok=0;
 if(fclose(file)!=0)ok=0;
 if(config&&d33_perf_clock()-stage>100000)d33_perf_event("config transaction flush/close",stage);
 if(ok){
  if(d33_path_exists(w->backup)&&remove(w->backup)!=0)ok=0;
  if(ok&&config){
   stage=d33_perf_clock();int same=d33_config_equal(w->temp,w->dest);
   if(d33_perf_clock()-stage>100000)d33_perf_event("config transaction compare",stage);
   if(same){
    ok=remove(w->temp)==0;
    d33_perf_event(ok?"config unchanged (kept original)":"config unchanged cleanup failed",stamp);
    d33_free_write(w);return ok;
   }
   stage=d33_perf_clock();
  }
  int backed=0;
  if(ok&&d33_path_exists(w->dest)){backed=rename(w->dest,w->backup)==0;if(!backed)ok=0;}
  if(ok&&rename(w->temp,w->dest)!=0)ok=0;
  if(!ok&&backed)d33_restore_backup(w->dest,w->backup);
  if(ok&&backed)remove(w->backup);
 }
 if(!ok)remove(w->temp);
 if(config)d33_perf_event(ok?"config transaction committed":"config transaction failed",stamp);
 d33_free_write(w);return ok;
}
