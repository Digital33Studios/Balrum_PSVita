"""Keep generated C in sync with the Vita GLFW default movement mapping."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/"classes/digital33/glfw/GLFW.c"
s=p.read_text()
for mask,old,new in [(16,265,87),(32,262,68),(64,264,83),(128,263,65)]:
 a=f'INT32_C({mask}), INT32_C({old})))';b=f'INT32_C({mask}), INT32_C({new})))'
 if a in s:
  assert s.count(a)==1
  s=s.replace(a,b)
 else: assert b in s
if s!=p.read_text():p.write_text(s)
