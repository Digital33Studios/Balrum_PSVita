"""Keep the packaged original cache read-only; seed a writable cache before Java startup."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/"main.c";s=p.read_text()
if '#include "cache_seed.h"' not in s:
 s='#include "cache_seed.h"\n'+s
 old='    setlocale(LC_CTYPE,"C.UTF-8");'
 assert old in s
 s=s.replace(old,old+'\n    if(!d33_cache_seed()) return 1;')
 p.write_text(s)
p=root/"file.c";s=p.read_text()
old='    const char *prefix=resource?"app0:/":"ux0:data/Balrum/";'
if 'resource=0; /* writable cache */' not in s:
 assert old in s
 s=s.replace(old,'    if(!strcmp(p,"files/cache")||!strncmp(p,"files/cache/",12))resource=0; /* writable cache */\n'+old)
 p.write_text(s)
