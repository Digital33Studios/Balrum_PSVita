"""Prepare the user's own unmodified Balrum 1.7 data. Python 3 and Java 11+ required."""
import argparse, json, pathlib, shutil, subprocess, sys, zlib
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pc_game",help="PC Balrum installation folder containing Balrum.jar and files")
    parser.add_argument("output",help="Parent directory in which a NEW Balrum folder is created")
    parser.add_argument("--java",default="java",help="Java 11+ executable")
    a=parser.parse_args()
    here=pathlib.Path(__file__).resolve().parent
    source=pathlib.Path(a.pc_game).resolve()
    dest=pathlib.Path(a.output).resolve()/"Balrum"
    if dest.exists():raise SystemExit("Output already exists; choose a new folder. No saves or data were overwritten.")
    if not (source/"Balrum.jar").is_file():raise SystemExit("Balrum.jar not found. Choose the PC game installation folder.")
    manifest=json.loads((here/"manifest.json").read_text())
    # Verify source before creating output, copy only known original files, never PC saves.
    problems=[]
    for name,meta in manifest["files"].items():
        p=source/name
        if not p.is_file():problems.append("Missing "+name);continue
        crc=0
        with p.open("rb") as f:
            for block in iter(lambda:f.read(1024*1024),b""):crc=zlib.crc32(block,crc)
        if p.stat().st_size!=meta["size"] or f"{crc:08x}"!=meta["crc32"]:problems.append("Different "+name)
    if problems:
        print("\n".join(problems[:30]),file=sys.stderr)
        raise SystemExit(f"{len(problems)} resource mismatches. Use a clean compatible Balrum 1.7 install. No files copied.")
    dest.mkdir(parents=True)
    try:
        for name in manifest["files"]:
            target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,target)
        maps=dest/"files/maps"
        # Converter reads only the known, copied original maps, not user-modified or extra maps.
        import os
        subprocess.run([a.java,"-Xmx1024m","-cp",str(here/"converter")+os.pathsep+str(source/"Balrum.jar"),"ConvertMaps",str(maps),str(maps)],check=True)
        assert {p.name for p in maps.glob("*.d33map")}=={pathlib.Path(n).name for n in manifest["maps"]}
        (maps/"manifest.txt").unlink()
        (dest/"data-ready-v1").write_text("Balrum 1.7 / Digital33 Studios data format 1\n",encoding="ascii")
    except Exception:
        print("Preparation failed; incomplete output has no ready marker. Use a new output folder on retry.",file=sys.stderr);raise
    print("SUCCESS:",dest)
    print("Copy the entire Balrum folder to ux0:data/ using VitaShell. Merge into existing Balrum folder; preserve saves and config.")
if __name__=="__main__":main()
