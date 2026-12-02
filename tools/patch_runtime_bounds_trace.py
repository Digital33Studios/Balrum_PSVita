"""Preserve original bounds-check stack before unwinding; print it only on fatal."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"classes/org/teavm/runtime/ExceptionHandling.c"
s=p.read_text()
if "D33 original bounds throw trace" not in s:
    a="void teavm_throwArrayIndexOutOfBoundsException() {"
    assert s.count(a)==1
    s=s.replace(a,a+"""
    /* D33 original bounds throw trace */
    d33_bounds_n=0;
    d33_bounds_at=d33_perf_clock();
    d33_bounds_phase=d33_perf_current_phase();
    for(void *f=teavm_stackTop;f&&d33_bounds_n<48;f=TEAVM_GET_NEXT_FRAME(f))
        d33_bounds_sites[d33_bounds_n++]=TEAVM_GET_CALL_SITE_ID(f);
""")
    a='fprintf(d33_trace,"RC3.2 FATAL");'
    assert s.count(a)==1
    s=s.replace(a,'fprintf(d33_trace,"RC3.3c FATAL at %u phase=%s",d33_perf_clock(),d33_perf_current_phase());')
    a='fputc(10,d33_trace);fclose(d33_trace);'
    assert s.count(a)==1
    s=s.replace(a,"""fputc(10,d33_trace);
            fprintf(d33_trace,"LAST_ORIGINAL_BOUNDS at %u phase=%s",d33_bounds_at,d33_bounds_phase?d33_bounds_phase:"none");
            for(int j=0;j<d33_bounds_n;j++) fprintf(d33_trace," %d",d33_bounds_sites[j]);
            fputc(10,d33_trace);fclose(d33_trace);""")
    s='#include "vita_timing.h"\nstatic int d33_bounds_sites[48],d33_bounds_n;\nstatic uint32_t d33_bounds_at;\nstatic const char *d33_bounds_phase;\n'+s
    p.write_text(s)
