"""Remove test-only exception logging from generated release code."""
import pathlib,sys,re
p=pathlib.Path(sys.argv[1])/"classes/org/teavm/runtime/ExceptionHandling.c"
s=p.read_text()
for label in ("exception","bounds"):
 pattern=r"    /\* D33 "+label+r" trace:[^\n]*\n    FILE \*trace=fopen\([^\n]*\n    if\(trace\)\{\n.*?\n    \}\n"
 s,n=re.subn(pattern,"",s,flags=re.S)
 assert n in (0,1)
 assert "D33 "+label+" trace:" not in s
if s!=p.read_text():p.write_text(s)
