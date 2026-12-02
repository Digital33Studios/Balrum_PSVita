"""Restore nonserialized sprite metadata on original cache-read path.
Derive each constant from the matching original builder, not from guessed IDs."""
import pathlib,re,sys
root=pathlib.Path(sys.argv[1]);p=root/"classes/sprites/Sprites_Global_DATA.c";s=p.read_text()
if "D33 RC5 original texture IDs" not in s:
    a=s.index("void meth_s_Sprites_Global_DATA_buildDatas(");b=s.index("\n}",a)
    calls=re.findall(r"(meth_\w+_build)\(\)",s[a:b]);assert len(calls)==125
    fields=[];other=[]
    for fn in calls:
        ns,cls=fn.removeprefix("meth_").removesuffix("_build").split("_",1)
        t=(root/"classes"/("guisystem" if ns=="g" else "sprites")/(cls+".c")).read_text()
        m=re.search(r"(?m)^.*?\b"+fn+r"\([^\n]*\) \{",t);body=t[m.end():t.index("\n}",m.end())]
        for field,value in re.findall(r"(?m)^\s*(sfld_\w+) = ([^;]+);",body):
            if field.endswith("_textureID") and re.fullmatch(r"INT32_C\(\d+\)",value):fields.append((field,value))
            else:other.append(field)
    assert len(fields)==117 and len(set(k for k,v in fields))==117
    assert sorted(other)==sorted(["sfld_s_Layer0andEnvEffs_TextCords_and_VertexOffs_DATA_esocsepp","sfld_s_Layer0andEnvEffs_TextCords_and_VertexOffs_DATA_nightfly"])
    a="    TEAVM_WITH_CALL_SITE_ID(14434, meth_s_GyikBoss_DATA_injectCacheableData());"
    assert s.count(a)==1
    s=s.replace(a,a+"\n    /* D33 RC5 original texture IDs: assigned after all class initialization. */\n    if(teavm_local_1){\n"+"".join(f"        {k} = {v};\n" for k,v in fields)+"    }")
    # Audit both paths without changing their behavior.
    a="    TEAVM_WITH_CALL_SITE_ID(14306, meth_b_XML_CacheHandler_readAllCaches(TEAVM_GET_STRING(719)));"
    assert s.count(a)==1
    check=" && ".join(f"({k}=={v})" for k,v in fields)
    s=s.replace(a,a+"\n    if("+check+")d33_perf_event(\"sprite metadata 117 verified\",d33_t);\n    else d33_perf_event(\"sprite metadata mismatch\",d33_t);")
    p.write_text(s)

# Scope fast existence checks to the original PCM startup checklist.
p=root/"classes/soundsys/AudioPCMCache.c";s=p.read_text()
if "D33 RC5 PCM directory snapshot" not in s:
    a=s.index("void meth_s_AudioPCMCache_checklist_decode(");b=s.index("\n}",a)+2
    body=s[a:b]
    start="teavm_label_1:;\n    teavm_local_7 = INT32_C(0);"
    assert body.count(start)==1
    body=body.replace(start,"""teavm_label_1:;
    /* D33 RC5 PCM directory snapshot */
    extern void d33_pcm_snapshot_begin(const uint16_t*,int32_t);
    extern int d33_pcm_snapshot_has(const uint16_t*,int32_t);
    extern void d33_pcm_snapshot_end(void);
    TeaVM_Array *d33_dir=sfld_b_FilePathHandlerOWL_cache_sounds?TEAVM_FIELD(sfld_b_FilePathHandlerOWL_cache_sounds,TeaVM_String,characters):NULL;
    d33_pcm_snapshot_begin(d33_dir?TEAVM_ARRAY_DATA(d33_dir,uint16_t):NULL,d33_dir?TEAVM_ARRAY_LENGTH(d33_dir):0);
    teavm_local_7 = INT32_C(0);""")
    a1="        teavm_local_1 = TEAVM_WITH_CALL_SITE_ID(31135, meth_b_FilePathHandlerOWL_getPath_0(teavm_local_1, teavm_local_5));"
    assert body.count(a1)==1
    body=body.replace(a1,"""        TeaVM_Array *d33_name=teavm_local_5?TEAVM_FIELD(teavm_local_5,TeaVM_String,characters):NULL;
        if(d33_name&&d33_pcm_snapshot_has(TEAVM_ARRAY_DATA(d33_name,uint16_t),TEAVM_ARRAY_LENGTH(d33_name))){
            ++teavm_local_8;continue;
        }
"""+a1)
    assert body.count("teavm_label_2:;")==1
    body=body.replace("teavm_label_2:;","teavm_label_2:;\n    d33_pcm_snapshot_end();")
    p.write_text(s[:a]+body+s[b:])
