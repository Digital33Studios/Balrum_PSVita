"""Persist the original Continue slot at manual/quicksave completion, not just normal shutdown."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1])
p=root/"classes/guisystem/escapemenu/LoadSave.c";s=p.read_text()
if "D33 persist Continue slot" not in s:
    helper=r"""
#include "Save_Load_Config.h"
#include <psp2/io/stat.h>
#include <stdio.h>
/* D33 persist Continue slot: do not change the original autosave selection policy. */
static void d33_persist_continue_slot(void) {
    int slot=sfld_g_Globals_continueFolderID_inGlobals;
    char path[128];SceIoStat st;
    if(slot>=0&&slot<20)
        snprintf(path,sizeof(path),"ux0:data/Balrum/files/saves/%d/pd.big",slot+1);
    else if(slot==20)
        snprintf(path,sizeof(path),"ux0:data/Balrum/files/saves/quicksave/pd.big");
    else return;
    if(sceIoGetstat(path,&st)<0||st.st_size<=0)return;
    if(sceIoGetstat("ux0:data/Balrum/files/saves/savesdata.dat",&st)<0||st.st_size<=0)return;
    meth_ge_Save_Load_Config_modify_config_andWrite();
}
"""
    # Insert after includes: use known declarations of game globals and configuration writer.
    a=re.search(r'(?m)^void meth_ge_LoadSave_init\(',s)
    assert a
    s=s[:a.start()]+helper+s[a.start():]
    for call in (157375,157427):
        pat=rf"(?m)^([ ]*)(TEAVM_WITH_CALL_SITE_ID\({call}, meth_ge_LoadSave_close\(\)\);)$"
        s,n=re.subn(pat,lambda m:m[0]+"\n"+m[1]+"d33_persist_continue_slot();",s)
        assert n==1,(call,n)
    p.write_text(s)
