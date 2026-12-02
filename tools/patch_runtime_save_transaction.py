"""Save-only staged replacements for Vita platforms that do not truncate existing files."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"file.c"
s=p.read_text()
if "D33 staged save replacement" not in s:
 def once(a,b):
  global s
  assert s.count(a)==1,a
  s=s.replace(a,b,1)
 once("static char* d33_fs_path(", '#include <save_transaction.h>\nstatic char* d33_fs_path(')
 once("    free(raw);return result;", "    free(raw);d33_recover_save(result);return result;")
 once("    FILE* file = fopen(mbName, modeString);", """    /* D33 staged save replacement */
    FILE* file = mode==2&&d33_save_path(mbName) ? d33_open_save(mbName) : fopen(mbName, modeString);""")
 once("    return fclose(handle) == 0;", "    int closed=d33_close_save(handle);\n    return closed>=0?closed:fclose(handle)==0;")
 once("    return fflush(handle) == 0;", "    int ok=fflush(handle)==0;if(!ok)d33_write_failed(handle);return ok;")
 once("    int32_t n=(int32_t) fwrite(data + offset, 1, size, handle); fflush(handle); return n;", "    int32_t n=(int32_t) fwrite(data + offset, 1, size, handle);\n    if(n!=size||fflush(handle)!=0)d33_write_failed(handle);return n;")
 p.write_text(s)
