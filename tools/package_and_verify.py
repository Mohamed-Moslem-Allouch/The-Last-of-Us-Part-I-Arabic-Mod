import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import psarc
from test_verify_archive import verify_archive

def main():
    base_dir = r"c:\Users\SlouMa\Desktop\tlou1"
    game_dir = r"E:\The Last of Us"
    psarc.OODLE_PATH = os.path.join(game_dir, "oo2core_9_win64.dll")

    # 1. Verify patched PSARC archive
    verify_archive(os.path.join(game_dir, "build", "pc", "main", "core.psarc"))

    # 2. Verify patched tlou-i.exe byte-for-byte
    with open(os.path.join(game_dir, "tlou-i.exe"), "rb") as f:
        exe = f.read()
    with open(os.path.join(base_dir, "tools", "mod_data", "func_hook.bin"), "rb") as f:
        hook = f.read()

    assert exe[0x2e35760:0x2e35760+32] == b' <font color="#%08X">:%s</font>\x00', "fmt1 mismatch!"
    assert exe[0x2e35780:0x2e35780+8] == b' :%s\x00\x00\x00\x00', "fmt2 mismatch!"
    assert exe[0x505078:0x505078+2] == b'\xeb\x17', "outline1 mismatch!"
    assert exe[0x21f5567:0x21f5567+2] == b'\xeb\x09', "outline2 mismatch!"
    assert exe[0x1fe5de4:0x1fe5de4+465] == hook, "func_hook mismatch!"
    print("EXE VERIFICATION PASSED: All 5 binary patches verified byte-for-byte!")

    # 3. Rebuild tools/mod_data.zip
    mod_data_dir = os.path.join(base_dir, "tools", "mod_data")
    mod_zip = os.path.join(base_dir, "tools", "mod_data.zip")
    with zipfile.ZipFile(mod_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, _, files in os.walk(mod_data_dir):
            for fn in files:
                fp = os.path.join(root, fn)
                arcname = os.path.relpath(fp, mod_data_dir).replace("\\", "/")
                zf.write(fp, arcname)
    print(f"Rebuilt {mod_zip} ({os.path.getsize(mod_zip):,} B)")

    # 4. Rebuild The_Last_of_Us_Part_I_Arabic_Mod_v1.2.0.zip (standalone C# installer)
    pkg_dir = os.path.join(base_dir, "nexus_package")
    out_zip = os.path.join(base_dir, "The_Last_of_Us_Part_I_Arabic_Mod_v1.2.0.zip")
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fn in ("TLOU_Arabic_Mod_Installer.exe", "README.txt"):
            zf.write(os.path.join(pkg_dir, fn), fn)
        for root, _, files in os.walk(os.path.join(pkg_dir, "mod_data")):
            for fn in files:
                fp = os.path.join(root, fn)
                zf.write(fp, os.path.relpath(fp, pkg_dir))
    print(f"Rebuilt {out_zip} ({os.path.getsize(out_zip):,} B)")

    # 5. Rebuild The_Last_of_Us_Part_I_Arabic_Mod_Nexus_Edition_v1.2.0.zip (no-exe edition)
    out_nex = os.path.join(base_dir, "The_Last_of_Us_Part_I_Arabic_Mod_Nexus_Edition_v1.2.0.zip")
    with zipfile.ZipFile(out_nex, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fn in ("Download_1Click_Installer.url", "INSTALL_INSTRUCTIONS.txt", "Install_Arabic_Mod.py", "README.txt"):
            zf.write(os.path.join(pkg_dir, fn), fn)
        for root, _, files in os.walk(os.path.join(pkg_dir, "mod_data")):
            for fn in files:
                fp = os.path.join(root, fn)
                zf.write(fp, os.path.relpath(fp, pkg_dir))
    print(f"Rebuilt {out_nex} ({os.path.getsize(out_nex):,} B)")

if __name__ == "__main__":
    main()
