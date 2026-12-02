"""Reconcile TeaVM C GC free-byte accounting after a consistent heap resize.

The generated resize routine updates the free-chunk table/lengths, but the
cached freeMemory value is left at its pre-resize value. This produces
negative counters after growth and inflates the next resize estimate.
At this point the collector has already repaired/rebuilt its free list;
use its own existing accounting routine, without changing allocation,
collection, relocation or heap limits.
"""
import pathlib
import sys

p = pathlib.Path(sys.argv[1]) / "classes/org/teavm/runtime/GC.c"
s = p.read_text()
marker = "/* D33 reconcile resized free chunks */"
if marker not in s:
    start = s.index("void meth_otr_GC_resizeHeapConsistent(int64_t teavm_local_1) {")
    end = s.index("void meth_otr_GC_resizeHeapIfNecessary(", start)
    body = s[start:end]
    old = "        return;\n    }\n}\n"
    assert body.endswith(old), "Unexpected TeaVM resize routine"
    assert body.count("teavm_gc_resizeHeap(teavm_local_1);") == 2
    body = body[:-len(old)] + (
        "        /* D33 reconcile resized free chunks */\n"
        "        meth_otr_GC_updateFreeMemory();\n" + old
    )
    p.write_text(s[:start] + body + s[end:])
