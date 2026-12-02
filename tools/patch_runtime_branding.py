"""Insert the supplied D33 splash before the untouched original splash."""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1])
base = pathlib.Path(sys.argv[2])
asset = base / "resources/digital33-splash.png"
raw = asset.read_bytes()
assert raw[:8] == b"\x89PNG\r\n\x1a\n"
assert int.from_bytes(raw[16:20], "big") == 960
assert int.from_bytes(raw[20:24], "big") == 544
header = base / "native/digital33_splash_data.h"
data = "#pragma once\nstatic const unsigned char d33_splash_png[] = {\n"
data += "".join("    " + ",".join(str(x) for x in raw[i:i+24]) + ",\n" for i in range(0, len(raw), 24))
data += "};\n"
if not header.exists() or header.read_text() != data:
    header.write_text(data)

def patch(path, old, new, marker):
    p = root / path
    s = p.read_text()
    if marker not in s:
        assert s.count(old) == 1, (path, old)
        p.write_text(s.replace(old, new))

patch("classes/boot/BootRender.c",
      "void meth_b_BootRender_renderBoot_Balc_Logo() {",
      """void meth_b_BootRender_renderBoot_Balc_Logo() {
    /* D33 first splash uses the existing fade/renderer. */
    extern int32_t d33_splash_texture(void);
    int32_t d33_logo = d33_splash_texture();
    if (d33_logo > 0) {
        meth_g_Main_Render_clearFrameBuffer();
        meth_g_Textures_bindTexture(d33_logo);
        meth_g_RenderDispatch_fastBootLoadingDO_RENDER(0.0f,0.0f,
            (float)sfld_g_Globals_horizontalreso,(float)sfld_g_Globals_verticalreso,
            0.0f,0.0f,1.0f,1.0f,1.0f,1.0f,1.0f,
            (float)sfld_g_Main_Render_bootlogoFade);
        return;
    }""", "D33 first splash")
patch("classes/gamedir/Main_Render.c",
      "        sfld_g_Main_Render_bootlogoFade = 0.0;\n        TEAVM_WITH_CALL_SITE_ID(16647,",
      """        sfld_g_Main_Render_bootlogoFade = 0.0;
        /* D33 first splash finished: restart the original logo timer. */
        extern int32_t d33_splash_finish(void);
        if (d33_splash_finish()) {
            sfld_g_Main_Render_bootlogoFade = 0x1.47ae14p-8;
            sfld_g_Main_Render_balcLogoStay = INT32_C(25);
            sfld_g_Main_Render_bootlogoBackFade = INT32_C(0);
            TEAVM_RELEASE_STACK;
            return;
        }
        TEAVM_WITH_CALL_SITE_ID(16647,""", "D33 first splash finished")

# Preserve the original OWL credit verbatim. The renderer's multiline parser
# merges the third line; register and draw a separate single-line OWL string.
p = root / "strings.c"
s = p.read_text()
credit = "PSVita Port by Digital33Studios"
original = r"Balrum 1.7 by Balcony Team %n%Copyright \u00a9 All Rights Reserved"
original_entry = '    TEAVM_STRING(61, -759099251,u"' + original + '"), // string #743'
s, count = re.subn(r'^    TEAVM_STRING\([^\n]+// string #743$', lambda _: original_entry, s, flags=re.M)
assert count == 1
h = 0
for c in credit:
    h = (31*h + ord(c)) & 0xffffffff
if h >= 2**31: h -= 2**32
if "// D33 independent credit" not in s:
    n = int(re.search(r'teavm_stringPool\[(\d+)\] =', s)[1])
    s = s.replace(f"teavm_stringPool[{n}] =", f"teavm_stringPool[{n+1}] =", 1)
    s = s.replace(f"i < {n};", f"i < {n+1};", 1)
    end = s.index("\n};")
    s = s[:end] + f',\n    TEAVM_STRING({len(credit)}, {h},u"{credit}") // D33 independent credit #{n}' + s[end:]
    # The previous last line ends in a // comment: move the separating comma
    # before that comment, not after it.
    s = re.sub(r'(\)\s*)(// string #' + str(n-1) + r'),\n', r'\1, \2\n', s, count=1)
else:
    n = int(re.search(r'// D33 independent credit #(\d+)', s)[1])
p.write_text(s)

patch("classes/guisystem/GUI_Variables.c",
      "int32_t sfld_g_GUI_Variables_version;",
      "int32_t sfld_g_GUI_Variables_version;\nint32_t d33_menu_credit_index = -1;",
      "int32_t d33_menu_credit_index = -1;")
patch("classes/guisystem/GUI_Variables.c",
      "TEAVM_GET_STRING(743)));",
      f"""TEAVM_GET_STRING(743)));
    /* D33 register independent credit, original font 0 and RGBA. */
    d33_menu_credit_index = TEAVM_WITH_CALL_SITE_ID(27089, meth_gf_Fontsystem_identify_and_put_global_OWL_String_array(INT32_C(0), 1.0f, 1.0f, 1.0f, 1.0f, TEAVM_GET_STRING({n})));""",
      "D33 register independent credit")
patch("classes/guisystem/GUI_Render.c",
      "TEAVM_WITH_CALL_SITE_ID(176992, meth_gf_Fontsystem_render_from_global_OWL_String_1(teavm_local_5, INT32_C(5), teavm_local_2, 0x1.666666p-1f));",
      """TEAVM_WITH_CALL_SITE_ID(176992, meth_gf_Fontsystem_render_from_global_OWL_String_1(teavm_local_5, INT32_C(5), teavm_local_2, 0x1.666666p-1f));
            /* D33 independent credit draw: preserve original bottom anchor. */
            extern int32_t d33_menu_credit_index;
            if (d33_menu_credit_index >= 0) {
                cls_go_GUI_List_Element *d33_credit = TEAVM_WITH_CALL_SITE_ID(176992, meth_ju_ArrayList_get(sfld_gf_Fontsystem_global, d33_menu_credit_index));
                int32_t d33_y = teavm_local_2 - d33_credit->fld_all_line_height;
                TEAVM_WITH_CALL_SITE_ID(176992, meth_gf_Fontsystem_render_from_global_OWL_String_1(d33_menu_credit_index, INT32_C(5), d33_y, 0x1.666666p-1f));
            }""",
      "D33 independent credit draw")
