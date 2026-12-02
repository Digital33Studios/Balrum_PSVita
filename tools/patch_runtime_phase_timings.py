"""Measure the original fixed-step loop without changing its timing or logic."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"classes/gamedir/Balrum.c"
s=p.read_text()
marker="/* D33 aggregate loop phase timings */"
if marker not in s:
 a="        TEAVM_WITH_CALL_SITE_ID(923, meth_g_Balrum_input());"
 b="        TEAVM_WITH_CALL_SITE_ID(926, meth_g_Balrum_render());\n        TEAVM_WITH_CALL_SITE_ID(927, meth_g_Balrum_displayUpdate());"
 assert s.count(a)==1 and s.count(b)==1
 s=s.replace(a,"        "+marker+"\n        uint32_t d33_sim_start=d33_perf_clock();\n"+a)
 s=s.replace(b,"        uint32_t d33_render_start=d33_perf_clock();\n"
  "        TEAVM_WITH_CALL_SITE_ID(926, meth_g_Balrum_render());\n"
  "        uint32_t d33_present_start=d33_perf_clock();\n"
  "        TEAVM_WITH_CALL_SITE_ID(927, meth_g_Balrum_displayUpdate());\n"
  "        d33_perf_work(d33_render_start-d33_sim_start,d33_present_start-d33_render_start,d33_perf_clock()-d33_present_start);")
 p.write_text(s)
