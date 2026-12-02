import pathlib,sys
root=pathlib.Path(sys.argv[1])
def edit(name,fn):
 p=root/name;p.write_text(fn(p.read_text()))
def replace(s,a,b):
 assert a in s,a
 return s.replace(a,b)
edit("main.c",lambda s: "unsigned int _newlib_heap_size_user=192*1024*1024;\n#include <psp2/io/fcntl.h>\n#include <psp2/io/stat.h>\n#include <locale.h>\n"+replace(replace(s,"teavm_initHeap(4194304, 8388608);","teavm_initHeap(33554432, 100663296);"),"int main(int argc, char** argv) {","int main(int argc, char** argv) {\n    sceIoMkdir(\"ux0:data/Balrum\",0777);\n    sceIoMkdir(\"ux0:data/Balrum/files\",0777);\n    sceIoMkdir(\"ux0:data/Balrum/files/saves\",0777);\n    sceIoMkdir(\"ux0:data/Balrum/files/saves/tmp\",0777);\n    setlocale(LC_CTYPE,\"C.UTF-8\");\n"))
# Route only immutable resources to app0; keep all mutable saves/config in the isolated data folder.
def fs(s):
 s=replace(s,"#if TEAVM_UNIX\n","#if TEAVM_UNIX || TEAVM_PSP\n")
 s=replace(s,"#include <pwd.h>","")
 start=s.index("int32_t teavm_file_homeDirectory")
 end=s.index("int32_t teavm_file_isFile",start)
 s=s[:start]+'''static char* d33_fs_path(char16_t* name,int32_t size) {
    char *raw=teavm_char16ToMb(name,size);
    if(!raw)return NULL;
    char *p=raw;while(*p=='/')p++;
    if(strstr(p,"/../")||!strcmp(p,"..")||!strncmp(p,"../",3)){
        free(raw);return strdup("ux0:data/Balrum/__invalid_path__");
    }
    int resource=!strcmp(p,"files")||(!strncmp(p,"files/",6)&&strcmp(p,"files/saves")&&strncmp(p,"files/saves/",12));
    const char *prefix=resource?"app0:/":"ux0:data/Balrum/";
    if(!strncmp(p,"app0:",5)||!strncmp(p,"ux0:data/Balrum/",16)){char *r=strdup(p);free(raw);return r;}
    size_t n=strlen(prefix)+strlen(p)+1;
    char *result=malloc(n);if(result)snprintf(result,n,"%s%s",prefix,p);
    free(raw);return result;
}
int32_t teavm_file_homeDirectory(char16_t** result){int32_t n;*result=teavm_mbToChar16("/", &n);return n;}
int32_t teavm_file_workDirectory(char16_t** result){return teavm_file_homeDirectory(result);}
int32_t teavm_file_tempDirectory(char16_t** result){int32_t n;*result=teavm_mbToChar16("/files/saves/tmp",&n);return n;}

'''+s[end:]
 # Avoid recursively calling the mapper inside itself.
 start=s.index("int32_t teavm_file_isFile")
 s=s[:start]+s[start:].replace("teavm_char16ToMb(name, nameSize)","d33_fs_path(name, nameSize)").replace("teavm_char16ToMb(newName, newNameSize)","d33_fs_path(newName, newNameSize)")
 return s
edit("file.c",fs)
# Preserve diagnostic output for native aborts in addition to ordinary Java print streams.
def log(s):
 s=replace(s,'#elif TEAVM_PSP\n                fprintf(stderr, "%ls", s);','#elif TEAVM_PSP\n                { FILE *f=fopen("ux0:data/Balrum_Game_Runtime.log","ab"); if(f){while(*s)fputc(*s++<128?(unsigned char)s[-1]:\'?\',f);fclose(f);} }')
 return s
edit("log.c",log)
