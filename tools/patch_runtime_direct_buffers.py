"""Repair native ByteBuffer ownership cleanup and allocation failure in TeaVM C."""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
gc = root / 'classes/org/teavm/runtime/GC.c'
bb = root / 'classes/java/nio/ByteBuffer.c'
g, b = gc.read_text(), bb.read_text()
marker = '/* D33 direct-buffer ownership */'
if marker not in g:
    def once(s, old, new):
        assert s.count(old) == 1, 'Unexpected generated runtime: ' + old[:100]
        return s.replace(old, new, 1)

    start = g.index('void meth_otr_GC_processDirectBuffers() {')
    end = g.index('void meth_otr_GC_processStringPool()', start)
    body = g[start:end]
    body = once(body,
        'if ((TEAVM_FIELD(teavm_local_1, TeaVM_Object, header) & (int32_t) INT32_C(0x80000000))) {',
        '/* Match sweep: old-generation owners survive a young collection. */\n'
        '        uint32_t flags = TEAVM_FIELD(teavm_local_1, TeaVM_Object, header);\n'
        '        if ((flags & UINT32_C(0x80000000)) ||\n'
        '                (!sfld_otr_GC_isFullGC && (flags & UINT32_C(0x40000000)))) {')
    body = once(body,
        'TEAVM_FIELD(teavm_local_2, cls_otr_RuntimeBuffer, fld_nextRef) = teavm_local_1;',
        'if (TEAVM_FIELD(teavm_local_2, cls_otr_RuntimeBuffer, fld_nextRef) != teavm_local_1) {\n'
        '                    TEAVM_FIELD(teavm_local_2, cls_otr_RuntimeBuffer, fld_nextRef) = teavm_local_1;\n'
        '                    /* During collection preserve sweep/mark card bits. */\n'
        '                    ((uint8_t*)teavm_gc_cardTable)[((char*)teavm_local_2 - (char*)teavm_gc_heapAddress) / teavm_gc_regionSize] &= (uint8_t)~1u;\n'
        '                }')
    body = once(body, 'if ((teavm_local_5 == NULL)) {\n                meth_otr_GC_free(teavm_local_5);',
        'if (teavm_local_5 != NULL) {\n'
        '                /* Only allocateDirect registers owners; views retain gcRef. */\n'
        '                cls_jn_ByteBufferNative* owner = teavm_local_1;\n'
        '                if (teavm_local_2 != (void*)&jn_ByteBufferNative_Cls ||\n'
        '                        owner->fld_gcRef != owner || owner->fld_base != NULL ||\n'
        '                        owner->fld_array != NULL || owner->fld_capacity < 0 ||\n'
        '                        owner->fld_address != teavm_local_5) abort();\n'
        '                uint64_t bytes = owner->fld_capacity ? owner->fld_capacity : 1;\n'
        '                if (d33_direct_live_bytes < bytes) abort();\n'
        '                d33_direct_live_bytes -= bytes;\n'
        '                d33_direct_freed_bytes += bytes;\n'
        '                ++d33_direct_frees;\n'
        '                meth_otr_GC_free(teavm_local_5);\n'
        '                owner->fld_address = NULL;')
    g = g[:start] + body + g[end:]
    g = '#include "../../../java/nio/ByteBufferNative.h"\n#include <stdlib.h>\n' + g
    g = once(g, 'void meth_otr_GC_processDirectBuffers() {', marker + '\n'
        'uint64_t d33_direct_allocated_bytes, d33_direct_freed_bytes, d33_direct_live_bytes;\n'
        'uint64_t d33_direct_peak_bytes, d33_direct_allocs, d33_direct_frees, d33_direct_retries;\n'
        'void meth_otr_GC_processDirectBuffers() {')
    b = once(b, '    teavm_local_5 = malloc(teavm_local_1);\n    memset(teavm_local_5, 0, teavm_local_1);\n    TEAVM_GC_ROOT_RELEASE(INT32_C(0));\n    TEAVM_GC_ROOT_RELEASE(INT32_C(1));\n    TEAVM_GC_ROOT_RELEASE(INT32_C(2));',
        '    ' + marker + '\n'
        '    extern uint64_t d33_direct_allocated_bytes, d33_direct_live_bytes, d33_direct_peak_bytes;\n'
        '    extern uint64_t d33_direct_allocs, d33_direct_retries;\n'
        '    TEAVM_GC_ROOT_RELEASE(INT32_C(0));\n'
        '    TEAVM_GC_ROOT_RELEASE(INT32_C(1));\n'
        '    TEAVM_GC_ROOT_RELEASE(INT32_C(2));\n'
        '    size_t bytes = teavm_local_1 ? (size_t)teavm_local_1 : 1;\n'
        '    teavm_local_5 = malloc(bytes);\n'
        '    if (!teavm_local_5) {\n'
        '        ++d33_direct_retries;\n'
        '        teavm_gc_collectFull();\n'
        '        teavm_local_5 = malloc(bytes);\n'
        '        if (!teavm_local_5) { teavm_outOfMemory(); abort(); }\n'
        '    }\n'
        '    memset(teavm_local_5, 0, bytes);\n'
        '    ++d33_direct_allocs;\n'
        '    d33_direct_allocated_bytes += bytes;\n'
        '    d33_direct_live_bytes += bytes;\n'
        '    if (d33_direct_live_bytes > d33_direct_peak_bytes) d33_direct_peak_bytes = d33_direct_live_bytes;')
    gc.write_text(g)
    bb.write_text(b)
else:
    assert marker in b, 'Partial direct-buffer patch'
