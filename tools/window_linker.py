import pathlib, subprocess
s=subprocess.check_output(["arm-vita-eabi-ld","--verbose"],text=True)
s=s.split("==================================================")[1]
needle="  . = DATA_SEGMENT_ALIGN (0x10000, 0x10000);"
assert s.count(needle)==1
# Reserve import metadata room before the writable PT_LOAD segment.
s=s.replace(needle,"  . = . + 0x4000;\n"+needle)
pathlib.Path("window-link.ld").write_text(s)
