"""Mirror the Java controller adapter into the generated TeaVM C tree."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"classes/digital33/glfw/GLFW.c"
s=p.read_text()
if "D33 shortcut layer" not in s:
 start=s.index("void meth_dg_GLFW_dispatchSample(")
 i=s.index("    if (sfld_dg_GLFW_window) {",start)
 end=i+len("    if (sfld_dg_GLFW_window) {")
 s=s[:end]+"\n        /* D33 shortcut layer */\n        teavm_local_1 = d33_window_map_buttons(teavm_local_1);"+s[end:]
 needle="        TEAVM_WITH_CALL_SITE_ID(30700, meth_dg_GLFW_keyEdge(sfld_dg_GLFW_lastButtons, teavm_local_1, INT32_C(1), INT32_C(258)));"
 assert s.count(needle)==1
 keys=[73,74,80,67,77,82,66,79,69,32,294]
 calls="".join(f"\n        TEAVM_WITH_CALL_SITE_ID(30700, meth_dg_GLFW_keyEdge(sfld_dg_GLFW_lastButtons, teavm_local_1, INT32_C({1<<(16+i)}), INT32_C({key})));" for i,key in enumerate(keys))
 s=s.replace(needle,needle+calls)
 p.write_text(s)
