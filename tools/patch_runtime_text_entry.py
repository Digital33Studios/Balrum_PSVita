"""Attach Vita IME to the original bounded UserCharacterInput loop."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"classes/gamedir/Input_Logic.c"
s=p.read_text()
marker="/* D33 Vita IME text field */"
if marker not in s:
    needle="int32_t meth_g_Input_Logic_userCharacterInput(void* teavm_local_1) {"
    assert s.count(needle)==1
    hook="""
    /* D33 Vita IME text field */
    if (teavm_local_1 && sfld_gf_Fontsystem_render) {
        cls_go_UserCharacterInput *field=teavm_local_1;
        TeaVM_Array *buf=field->fld_array;
        TeaVM_Array *font=sfld_gf_Fontsystem_render;
        if (buf) {
            int32_t edited=d33_window_text_edit((uint32_t)meth_jl_Object_identity(field),
                TEAVM_ARRAY_DATA(buf,uint16_t),field->fld_index,TEAVM_ARRAY_LENGTH(buf),
                TEAVM_ARRAY_DATA(font,void*),TEAVM_ARRAY_LENGTH(font));
            if (edited>=0) { field->fld_index=edited; return 1; }
            if (edited==-2) return 0;
        }
    }
"""
    p.write_text(s.replace(needle,needle+hook))
else:
    old="d33_window_text_edit((uint32_t)(uintptr_t)field,"
    new="d33_window_text_edit((uint32_t)meth_jl_Object_identity(field),"
    if old in s:
        assert s.count(old)==1
        p.write_text(s.replace(old,new))
