"""Compile generated TeaVM C as independent grouped translation units for iteration."""
import concurrent.futures,hashlib,os,pathlib,shlex,subprocess,sys
root=pathlib.Path(sys.argv[1]).resolve(); base=pathlib.Path(sys.argv[2]).resolve()
os.chdir(root)
groups=[]; group=[]; size=0
for name in pathlib.Path("all.txt").read_text().splitlines():
 name=name.strip()
 if not name:continue
 n=pathlib.Path(name).stat().st_size
 if group and size+n>4*1024*1024:groups.append(group);group=[];size=0
 group.append(name);size+=n
if group:groups.append(group)
prefix="#define _XOPEN_SOURCE\n#define __USE_XOPEN\n#define _GNU_SOURCE\n"
objdir=pathlib.Path("objects");objdir.mkdir(exist_ok=True)
flags=["-O0","-I"+str(base/"native"),"-I"+str(base/"tools/openal-vita/include")]
profile=os.environ.get("D33_RUNTIME_OPT","baseline")
if profile not in ("baseline","hot-o1","hot-ui-o1","hot-io-o1","hot-extra-o1"):
 raise ValueError("Unknown runtime optimization profile: "+profile)
hot_classes={"classes/gamedir/Balrum.c","classes/gamedir/Main_Render.c",
 "classes/gamedir/RenderWith_Legacy.c","classes/gamedir/RenderDispatch.c",
 "classes/gamedir/Game_Logic.c","classes/gamedir/Lighting.c",
 "classes/gamedir/NPC_Logic.c","classes/gamedir/Player_Logic.c"}
if profile in ("hot-ui-o1","hot-io-o1","hot-extra-o1"):
 hot_classes.update({"classes/guisystem/GUI_Logic.c","classes/guisystem/GUI_Render.c",
  "classes/guisystem/font/Fontsystem.c","classes/guisystem/font/OWL_String.c",
  "classes/digital33/gl/FixedGL.c","classes/digital33/glfw/GLFW.c"})
if profile in ("hot-io-o1","hot-extra-o1"):
 hot_classes.update({"classes/com/jcraft/jzlib/Deflate.c","classes/com/jcraft/jzlib/Inflate.c",
  "classes/savesystem/Save.c","classes/savesystem/Load.c","classes/gamedir/WorldLoad.c",
  "classes/java/io/FileOutputStream.c","classes/java/util/zip/GZIPOutputStream.c"})
if profile=="hot-extra-o1":
 hot_classes.update({"classes/gamedir/Input_Logic.c","classes/gamedir/Layer1.c",
  "classes/guisystem/objects/SimplePanel.c","classes/guisystem/logbook/Logbook.c","classes/maps/MapsDatabaseAndLoreDirt.c"})
opt_dir=pathlib.Path("objects-hot-o1")
if profile!="baseline":opt_dir.mkdir(exist_ok=True)
def compile_group(item):
 i,g=item
 hot=profile!="baseline" and bool(hot_classes.intersection(g))
 selected_flags=flags if not hot else ["-O1","-fwrapv","-fno-strict-aliasing",
  "-fno-delete-null-pointer-checks","-fno-optimize-sibling-calls",*flags[1:]]
 unit=(opt_dir if hot else objdir)/f"unit-{i:03d}.c"
 source=prefix+"".join('#include "../'+n+'"\n' for n in g)
 if not unit.exists() or unit.read_text()!=source:unit.write_text(source)
 obj=unit.with_suffix(".o");dep=unit.with_suffix(".d")
 stamp=unit.with_suffix(".flags")
 fingerprint=" ".join(selected_flags)
 # Migrate the pre-profile objects directory (previous script always used -O0).
 if obj.exists() and dep.exists() and not hot and not stamp.exists():
  stamp.write_text(fingerprint)
 if obj.exists() and dep.exists() and stamp.exists() and stamp.read_text()==fingerprint:
  # GCC dependency file uses make continuations; project paths have no spaces.
  deps=dep.read_text().replace("\\\n"," ").split(":",1)[1].split()
  if all(pathlib.Path(p).exists() and pathlib.Path(p).stat().st_mtime_ns<=obj.stat().st_mtime_ns for p in deps):return obj
 subprocess.run(["arm-vita-eabi-gcc",*selected_flags,"-MMD","-MF",str(dep),"-c",str(unit),"-o",str(obj)],check=True)
 stamp.write_text(fingerprint)
 print("Compiled group",i,"files",len(g),"profile",selected_flags[0],flush=True)
 return obj
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 objects=list(ex.map(compile_group,enumerate(groups)))
print("Compiled",len(objects),"groups",flush=True)
pathlib.Path("objects.rsp").write_text("\n".join(str(p) for p in objects)+"\n")
