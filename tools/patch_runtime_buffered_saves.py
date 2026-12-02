"""Avoid forced storage flushes on each write to an already staged save."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"file.c"
s=p.read_text()
marker="/* D33 buffered staged save writes */"
if marker not in s:
    old="    if(n!=size||fflush(handle)!=0)d33_write_failed(handle);return n;"
    assert s.count(old)==1
    s=s.replace(old,"    "+marker+"\n"
        "    if(n!=size||(!d33_find_write(handle)&&fflush(handle)!=0))d33_write_failed(handle);return n;")
    p.write_text(s)
