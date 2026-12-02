# Third-party license review (incomplete)

This is a review inventory, not a completed license compliance statement.

The native link command and build configuration identify these components. Before distributing a VPK, verify the exact source revisions and applicable licenses, supply the original license/copyright notices, and satisfy corresponding-source, relinking, and other obligations where applicable. Do not treat this inventory or credits as a substitute for required license texts.

| Component | Observed build information | Review status |
|---|---|---|
| TeaVM | 0.17.0 (class library and AOT compiler) | Apache-2.0; verify notices and embedded code |
| vitaGL | native library | LGPL-3.0; verify linked revision and relinking/source obligations |
| OpenAL Soft | 1.19.1, patched native build | local upstream COPYING included for review; verify modifications and LGPL obligations |
| kXML2 | 2.3.0 | verify exact source license and notices |
| libvorbis / libogg | VitaSDK libraries | verify versions and original notices |
| libpng / zlib | VitaSDK libraries | verify versions and original notices |
| vitaShark / shader compiler interface | native libraries | verify versions and license/redistribution requirements |
| VitaSDK runtime, mathneon, taiHEN stubs and other system import libraries | native linking | verify exact versions and applicable notices |

The original Balrum executable/game logic is proprietary; its distribution authorization is a separate requirement. The shader compiler module is not bundled in this release.

The upstream OpenAL Soft license text copied from the local 1.19.1 source archive is in `licenses/OpenAL-Soft-1.19.1-COPYING.txt`. Additional license texts and source/relinking materials remain to be verified. Do not publish the VPK until this review and the original game permission are complete.
