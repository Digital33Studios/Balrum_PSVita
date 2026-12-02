"""Bound the original fixed-step catch-up loop and add low-overhead phase markers."""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1])
p = root / "classes/gamedir/Balrum.c"
s = p.read_text()
marker = "/* D33 bounded simulation catch-up */"
if marker not in s:
    s = '#include "vita_timing.h"\n' + s
    def before(call, phase):
        global s
        pattern = r"(?m)^( +)(TEAVM_WITH_CALL_SITE_ID\(" + str(call) + r",)"
        s, n = re.subn(pattern, lambda m: m[1] + 'd33_perf_mark("' + phase + '");\n' + m[1] + m[2], s)
        assert n == 1, call
    for call, phase in [(972,"original boot"),(973,"legacy loop"),(974,"fixed step loop"),
                        (947,"display update"),(948,"poll input"),(952,"walk player"),
                        (953,"walk NPCs"),(955,"input"),(957,"game logic"),(959,"world rendering")]:
        before(call, phase)
    old = "        teavm_local_3 = (teavm_local_3 + teavm_local_8);"
    assert s.count(old) == 1
    s = s.replace(old, old + '\n        ' + marker +
        '\n        if (teavm_local_3 > 4.0 * teavm_local_1) {\n'
        '            teavm_local_3 = 4.0 * teavm_local_1;\n'
        '            d33_perf_overrun();\n'
        '        }')
    old = "            teavm_local_6 = (teavm_local_6 + INT64_C(1));"
    assert s.count(old) == 1
    s = s.replace(old, "            d33_perf_tick();\n" + old)
    p.write_text(s)

p = root / "classes/boot/Boot.c"
s = p.read_text()
if "/* D33 boot phases */" not in s:
    s = '#include "vita_timing.h"\n/* D33 boot phases */\n' + s
    for call, phase in [
        (1134,"boot file paths"),(1182,"boot native libraries"),(1186,"boot GLFW"),
        (1188,"boot legacy GL"),(1191,"boot color data"),(1192,"boot texture cache"),
        (1194,"boot texture upload"),(1195,"boot loading screen"),(1196,"boot audio"),
        (1197,"boot full texture cache"),(1199,"boot textures"),(1200,"boot large textures"),
        (1204,"boot map database"),(1212,"boot NPC database"),(1214,"boot fonts"),
        (1217,"boot texts"),(1222,"boot item database"),(1225,"boot sprite cache"),
        (1239,"boot surroundings"),(1246,"boot dialogue database"),
        (1263,"boot menu world"),(1265,"boot GUI"),(1276,"boot lighting"),(1287,"boot config write")]:
        pattern = r"(?m)^( +)(TEAVM_WITH_CALL_SITE_ID\(" + str(call) + r",)"
        s, n = re.subn(pattern, lambda m: m[1] + 'd33_perf_mark("' + phase + '");\n' + m[1] + m[2], s)
        assert n == 1, call
    p.write_text(s)
