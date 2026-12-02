"""Record originating null-check frames before Java unwinds, without normal-path I/O."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"classes/org/teavm/runtime/ExceptionHandling.c"
s=p.read_text()
if "D33 original null throw trace" not in s:
    a="void teavm_throwNullPointerException() {"
    assert s.count(a)==1
    s=s.replace(a,a+"""
    /* D33 original null throw trace */
    d33_null_n=0;
    for(void *f=teavm_stackTop;f&&d33_null_n<48;f=TEAVM_GET_NEXT_FRAME(f))
        d33_null_sites[d33_null_n++]=TEAVM_GET_CALL_SITE_ID(f);
""")
    s="static int d33_null_sites[48],d33_null_n;\n"+s
    a='fprintf(d33_trace,"RC2.8 FATAL");'
    assert s.count(a)==1
    s=s.replace(a,'fprintf(d33_trace,"RC3.2 FATAL");')
    a="fputc(10,d33_trace);fclose(d33_trace);"
    assert s.count(a)==1
    s=s.replace(a,"""fputc(10,d33_trace);
            fprintf(d33_trace,"LAST_ORIGINAL_NULL");
            for(int j=0;j<d33_null_n;j++) fprintf(d33_trace," %d",d33_null_sites[j]);
            fputc(10,d33_trace);fclose(d33_trace);""")
    p.write_text(s)
