"""Persist original panel geometry after a completed drag; log fatal callsite IDs."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/guisystem/escapemenu/Save_Load_Config.c"
s=p.read_text()
if "D33 panel gesture persistence" not in s:
    body=s.split("void meth_ge_Save_Load_Config_modify_config_andWrite() {",1)[1].split("void meth_ge_Save_Load_Config_createDefaultConfigDatabase()",1)[0]
    pairs=list(dict.fromkeys(re.findall(r"teavm_local_1 = (sfld_\w+);\s+TEAVM_GC_ROOT\([^\n]+\);\s+teavm_local_11 = TEAVM_FIELD\([^\n]+cls_go_SimplePanel, (fld_(?:stx|sty|wd|ht))\);",body)))
    assert len(pairs)>=38, len(pairs)
    names=list(dict.fromkeys(a for a,b in pairs))
    code="\n/* D33 panel gesture persistence: use the original config writer only after changed geometry. */\n"
    code+="static int d33_panel_snapshot(int32_t *v) {\n"
    code+="    if (!sfld_ge_Save_Load_Config_configDatabase) return 0;\n"
    for name in names: code+=f"    if (!{name}) return 0;\n"
    for i,(name,field) in enumerate(pairs): code+=f"    v[{i}]=TEAVM_FIELD({name}, cls_go_SimplePanel, {field});\n"
    code+=f"    return 1;\n}}\nvoid d33_panel_gesture(int pressed) {{\n    static int active;\n    static int32_t before[{len(pairs)}];\n    int32_t after[{len(pairs)}];\n    if (pressed) {{ if (!active) active=d33_panel_snapshot(before); return; }}\n    if (!active) return;\n    active=0;\n    if (!d33_panel_snapshot(after)) return;\n    for (unsigned i=0;i<sizeof(before)/sizeof(before[0]);i++) {{\n        if (before[i]!=after[i]) {{ meth_ge_Save_Load_Config_modify_config_andWrite(); break; }}\n    }}\n}}\n"
    p.write_text(s+code)
    print("Original persisted panel fields:",len(pairs))
p=root/"classes/gamedir/Balrum.c"
s=p.read_text()
if "D33 panel gesture hook" not in s:
    a="    TEAVM_WITH_CALL_SITE_ID(955, meth_g_Input_Logic_input());"
    assert s.count(a)==1
    s="extern void d33_panel_gesture(int pressed);\n"+s.replace(a,a+"\n    /* D33 panel gesture hook */\n    d33_panel_gesture(sfld_dg_GLFW_mouseMask & 1);")
    p.write_text(s)
p=root/"classes/org/teavm/runtime/ExceptionHandling.c"
s=p.read_text()
if "D33 fatal callsite trace" not in s:
    a="        meth_otr_ExceptionHandling_printStack();"
    assert s.count(a)==1
    s="#include <stdio.h>\n"+s.replace(a,"""        /* D33 fatal callsite trace: no I/O for handled exceptions. */
        FILE *d33_trace=fopen("ux0:data/Balrum_Fatal_CallSites.log","ab");
        if(d33_trace){
            fprintf(d33_trace,"RC2.8 FATAL");
            void *d33_frame=teavm_stackTop;
            for(int i=0;d33_frame&&i<32;i++,d33_frame=TEAVM_GET_NEXT_FRAME(d33_frame))
                fprintf(d33_trace," %d",TEAVM_GET_CALL_SITE_ID(d33_frame));
            fputc(10,d33_trace);fclose(d33_trace);
        }
"""+a)
    p.write_text(s)
