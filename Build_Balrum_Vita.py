"""Build BALRUM locally from the user's own supported PC installation. No game binaries shipped."""
from pathlib import Path
import argparse, hashlib, json, os, shlex, shutil, subprocess, sys, urllib.request, zipfile
KIT=Path(__file__).resolve().parent
ORIGINAL_SHA="64de65ba4f8e49ba039037fc76a9721058d96ca8d27d6bf3149db3727b5dad7c"
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def run(args,cwd=None):
    args=list(map(str,args))
    print("RUN",*args,flush=True)
    subprocess.run(args,cwd=cwd,check=True)
def linux_path(p):
    return subprocess.check_output(["wsl.exe","-e","wslpath","-a",str(p)],text=True).strip()
def linux(w,cmd):
    run(["wsl.exe","-e","sh","-lc","cd "+shlex.quote(linux_path(w))+" && "+cmd])
def dependency(w,meta,name,cache,m2):
    info=meta[name];p=w/"deps"/name;p.parent.mkdir(exist_ok=True)
    candidates=[]
    if cache:candidates.append(cache/name)
    if "maven_path" in info:candidates.append(m2/info["maven_path"])
    for c in candidates:
        if c.is_file() and sha(c)==info["sha256"]:
            shutil.copyfile(c,p);break
    else:
        print("Downloading",name,flush=True)
        with urllib.request.urlopen(info["url"],timeout=90) as response,p.open("xb") as f:shutil.copyfileobj(response,f)
    if sha(p)!=info["sha256"]:raise RuntimeError("Dependency fingerprint mismatch: "+name)
    return p
def generate_java(w,original,m2,cache,mvn):
    b=w/"build";b.mkdir()
    helper=w/"helper";helper.mkdir()
    t=w/"tools"
    meta=json.loads((t/"dependencies.json").read_text())
    asm=[dependency(w,meta,n+"-9.10.1.jar",cache,m2) for n in ("asm","asm-tree","asm-commons")]
    cp=os.pathsep.join(map(str,[helper,*asm]))
    run(["javac","-cp",cp,"-d",helper,*sorted(t.glob("Patch*.java"))])
    run(["javac","-cp",original,"-d",helper,t/"GenerateSaveTypes.java"])
    run(["java","-cp",os.pathsep.join(map(str,[helper,original])),"GenerateSaveTypes",w/"src/main/java/digital33/save/SaveTypes.java",b/"save-format-schema.txt",b/"save-allocate-classes.txt"])
    chain=[("PatchGameXml","Balrum-xml-patched.jar"),("PatchGameChannels","Balrum-xml-channel-patched.jar"),("PatchGameMaps","Balrum-xml-channel-map-patched.jar"),("PatchGameFixedGL","Balrum-xml-channel-map-fixedgl.jar"),("PatchGameWindow","Balrum-xml-channel-map-fixedgl-window.jar"),("PatchLegacyProfile","Balrum-legacy-profile.jar"),("PatchGameImages","Balrum-legacy-png.jar"),("PatchGameVorbis","Balrum-legacy-png-vorbis.jar"),("PatchGameOpenAL","Balrum-legacy-png-vorbis-openal.jar"),("PatchGameScheduler","Balrum-scheduler.jar"),("PatchGameSave","Balrum-runtime.jar")]
    prev=original
    for patch,name in chain:
        dst=b/name;extra=[]
        if patch=="PatchGameScheduler":
            run(["javac","--release","8","-cp",prev,"-d",helper,t/"CooperativeTextureTemplate.java"])
            extra=[helper/"tasks/CooperativeTextureTemplate.class"]
        if patch=="PatchGameSave":extra=[b/"save-allocate-classes.txt","true"]
        run(["java","-cp",cp,patch,prev,dst,*extra]);prev=dst
    run([mvn,"-Dmaven.repo.local="+str(m2),"-Dgame.jar="+str(prev),"-Dentry=digital33.VitaGameMain","-Dout=game-bootstrap-c","-B","compile","org.teavm:teavm-maven-plugin:0.17.0:compile"],cwd=w)
    g=b/"game-bootstrap-c"
    for n in json.loads((t/"native_patches.json").read_text()):
        args=[sys.executable,t/n,g]
        if n=="patch_probe_runtime.py":args.append("Balrum_Game_Runtime.log")
        if n=="patch_runtime_branding.py":args.append(w)
        run(args,cwd=w)
    run([sys.executable,t/"apply_standalone.py"],cwd=w)
def build_openal(w,m2,cache,openal):
    dest=w/"tools/openal-vita"
    if openal:
        if not (openal/"lib/libopenal.a").is_file():raise RuntimeError("OpenAL prefix lacks lib/libopenal.a")
        shutil.copytree(openal,dest);return
    meta=json.loads((w/"tools/dependencies.json").read_text())
    archive=dependency(w,meta,"openal-soft-1.19.1.tar.gz",cache,m2)
    # The input archive has been SHA256 verified against the known upstream source.
    linux(w,"tar -xzf deps/openal-soft-1.19.1.tar.gz -C tools/openal-source && cd tools/openal-source/openal-soft-openal-soft-1.19.1 && patch -p1 < ../openal-vita.patch")
    linux(w,"sh tools/build_openal.sh")
def package(w,dest):
    art=w/"resources/livearea/sce_sys"
    required=("icon0.png","pic0.png","livearea/contents/template.xml","livearea/contents/bg0.png","livearea/contents/frame1.png")
    for name in required:
        if not (art/name).is_file():raise RuntimeError("Missing supplied LiveArea artwork: "+name)
    linux(w,'export PATH="/usr/local/vitasdk/bin:$PATH"; vita-mksfoex -s TITLE_ID=D33B00017 -s APP_VER=01.00 BALRUM resources/livearea/sce_sys/param.sfo')
    exe=w/"build/standalone-data-build/eboot.bin"
    files={"eboot.bin":exe,"d33/default-config.xml":w/"resources/vita-default-config.xml"}
    for name in (*required,"param.sfo"):
        files["sce_sys/"+name]=art/name
    with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n,p in sorted(files.items()):z.write(p,n)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and set(z.namelist())==set(files)
        assert hashlib.sha256(z.read("eboot.bin")).hexdigest()==sha(exe)
    print("LOCAL VPK",dest,sha(dest),flush=True)
def prepare(w,pc,out):
    converter=w/"converter";converter.mkdir()
    run(["javac","--release","11","-cp",pc/"Balrum.jar","-d",converter,w/"tools/ConvertMaps.java",w/"tools/MapInventory.java",w/"src/main/java/digital33/map/MapCodec.java"])
    run([sys.executable,w/"Prepare_Balrum_Data.py",pc,out],cwd=w)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pc_game");ap.add_argument("output",help="NEW output directory outside the builder folder; no spaces")
    ap.add_argument("--maven-repo",default=str(Path.home()/".m2/repository"))
    ap.add_argument("--mvn",default="mvn.cmd")
    ap.add_argument("--dependency-cache",help="Optional directory of verified upstream dependency archives")
    ap.add_argument("--openal-prefix",help="Optional preinstalled matching OpenAL Soft 1.19.1 Vita build")
    a=ap.parse_args()
    if os.name!="nt":raise SystemExit("This launcher requires Windows with WSL.")
    pc=Path(a.pc_game).resolve();out=Path(a.output).resolve();original=pc/"Balrum.jar"
    if not original.is_file() or sha(original)!=ORIGINAL_SHA:raise SystemExit("Unsupported Balrum.jar. Use the verified clean GOG 1.7 build.")
    if out.exists() or out==KIT or KIT in out.parents or out==pc or pc in out.parents:raise SystemExit("Choose a NEW output directory outside the kit and PC installation.")
    if any(c.isspace() for c in str(out)):raise SystemExit("Output path must not contain spaces.")
    for cmd in ["java","javac","wsl.exe",a.mvn]:
        if not shutil.which(cmd) and not Path(cmd).is_file():raise SystemExit("Missing tool: "+cmd)
    linux(KIT,'test -x /usr/local/vitasdk/bin/arm-vita-eabi-gcc && command -v python3 && command -v cmake && command -v patch')
    out.mkdir()
    w=out/"work";shutil.copytree(KIT,w,ignore=shutil.ignore_patterns("__pycache__",".git"))
    m2=Path(a.maven_repo).resolve()
    cache=Path(a.dependency_cache).resolve() if a.dependency_cache else None
    # Validate and prepare the owned game data before expensive compilation.
    prepare(w,pc,out)
    generate_java(w,original,m2,cache,a.mvn)
    build_openal(w,m2,cache,Path(a.openal_prefix).resolve() if a.openal_prefix else None)
    linux(w,"sh tools/build_local_external.sh")
    package(w,out/"BALRUM.vpk")
    (out/"BUILD_COMPLETE.txt").write_text("Local VPK and prepared data generated. Do not distribute either. Copy Balrum/ to ux0:data/ and install BALRUM.vpk. Back up existing saves.\n",encoding="ascii")
    print("SUCCESS",out,flush=True)
if __name__=="__main__":main()
