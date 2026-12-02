"""Adapt generated TeaVM 0.17.0 C *probe* runtime only; not production."""
import pathlib, sys
root = pathlib.Path(sys.argv[1])
logname = sys.argv[2] if len(sys.argv)>2 else "Balrum_TeaVM_Probe.log"
assert logname.isascii() and logname.replace("_","").replace(".","").isalnum()
def replace(name, old, new):
    p = root / name
    s = p.read_text()
    if old not in s:
        raise RuntimeError(f"Unexpected TeaVM source: {name}: {old}")
    p.write_text(s.replace(old,new))
replace("definitions.h", "#ifdef __PSP__", "#if defined(__PSP__) || defined(__vita__)")
replace("fiber.c", "#include <pspkernel.h>", "#include <psp2/kernel/threadmgr.h>")
replace("time.c", "#include <math.h>", "#include <math.h>\n#include <psp2/kernel/processmgr.h>\n#include <sys/time.h>")
replace("time.c", "return (int64_t) sceKernelLibcTime(NULL) * 1000;", "struct timeval tv; gettimeofday(&tv, NULL); return (int64_t)tv.tv_sec * 1000 + tv.tv_usec / 1000;")
replace("time.c", "return (int64_t) sceKernelLibcTime(NULL) * 1000000000;", "return (int64_t)sceKernelGetProcessTimeWide() * 1000;")
replace("main.c", "teavm_initHeap(4194304, 134217728);", "teavm_initHeap(4194304, 8388608);")
replace("log.c", "putwchar(c);", 'FILE* probe = fopen("ux0:data/'+logname+'", "ab"); if (probe) { fputc(c, probe); fclose(probe); }')
