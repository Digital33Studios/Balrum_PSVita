"""Replace character-at-a-time storage transactions with bounded line logging."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"log.c"
s=p.read_text()
if "D33 line-buffered runtime logging" not in s:
 old='FILE* probe = fopen("ux0:data/Balrum_Game_Runtime.log", "ab"); if (probe) { fputc(c, probe); fclose(probe); }'
 assert s.count(old)==1
 header='/* D33 line-buffered runtime logging: retain newline-delimited output. */\n'
 header+='static unsigned char d33_log_buffer[1024];\nstatic size_t d33_log_used;\n'
 header+='static void d33_log_flush(void) {\n'
 header+='    if (!d33_log_used) return;\n'
 header+='    FILE *f=fopen("ux0:data/Balrum_Game_Runtime.log","ab");\n'
 header+='    if(f){fwrite(d33_log_buffer,1,d33_log_used,f);fclose(f);}\n'
 header+='    d33_log_used=0;\n}\n'
 s=s.replace('#if !TEAVM_CUSTOM_LOG','#if !TEAVM_CUSTOM_LOG\n'+header,1)
 s=s.replace(old,'d33_log_buffer[d33_log_used++]=(unsigned char)c;\n            if(c==10||d33_log_used==sizeof(d33_log_buffer))d33_log_flush();')
 s=s.replace('{ FILE *f=fopen("ux0:data/Balrum_Game_Runtime.log","ab");','{ d33_log_flush(); FILE *f=fopen("ux0:data/Balrum_Game_Runtime.log","ab");',1)
 p.write_text(s)
