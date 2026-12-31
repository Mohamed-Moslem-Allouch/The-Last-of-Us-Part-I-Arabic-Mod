import os, pefile, struct, capstone

def build_subtitle_hook_bytes(backup_path: str) -> tuple[int, int, bytes]:
    """
    Assembles the improved <=465-byte x86-64 hook for function 0x141fe69e4:
      1. Respects the in-game 'Subtitle Names' toggle ([rcx + 0x22ec0]).
      2. Writes dialogue FIRST into out_buf (rbx).
      3. Calls IsWhitespaceOrEmpty (0x141fe81dc) on DIALOGUE ONLY BEFORE adding
         any speaker tag, so empty/breath cues NEVER flash a bare ':SPEAKER'!
      4. Formats the speaker tag and inserts it right BEFORE the first '<br>'
         (on Line 1 top-right) on multi-line subtitles, or at the end on single-line
         subtitles!
    """
    pe = pefile.PE(backup_path, fast_load=True)
    image_base = pe.OPTIONAL_HEADER.ImageBase

    func_va = 0x141fe69e4
    func_off = pe.get_offset_from_rva(func_va - image_base)
    func_len = 0x141fe6bb5 - 0x141fe69e4  # 465 bytes

    cookie_va = 0x141fe69fd + 7 + 0x15d9204
    lookup_speaker_va = 0x14048eb40
    color_func_va = 0x1411b7754
    sprintf_va = 0x1403c36e0
    utf8_to_utf16_va = 0x141e59b18
    is_empty_va = 0x141fe81dc
    security_check_va = 0x140fa8c80

    fmt1_va = image_base + pe.get_rva_from_offset(0x2e35760)
    fmt2_va = image_base + pe.get_rva_from_offset(0x2e35780)
    db_ptr_va = 0x141fe6aa2 + 7 + 0x1484ef7

    class Assembler:
        def __init__(self, base_va):
            self.base_va = base_va
            self.code = bytearray()
            self.labels = {}
            self.fixups = []

        def cur_va(self):
            return self.base_va + len(self.code)

        def label(self, name):
            self.labels[name] = self.cur_va()

        def emit(self, bs):
            self.code.extend(bs)

        def call_va(self, target_va):
            va = self.cur_va()
            disp = target_va - (va + 5)
            self.emit(b'\xe8' + struct.pack('<i', disp))

        def lea_rip(self, prefix_bytes, target_va):
            va = self.cur_va()
            inst_len = len(prefix_bytes) + 4
            disp = target_va - (va + inst_len)
            self.emit(prefix_bytes + struct.pack('<i', disp))

        def jmp_near(self, name):
            va = self.cur_va()
            self.fixups.append((len(self.code), va, name, 'jmp_near'))
            self.emit(b'\xe9\x00\x00\x00\x00')

        def je_near(self, name):
            va = self.cur_va()
            self.fixups.append((len(self.code), va, name, 'jcc_near'))
            self.emit(b'\x0f\x84\x00\x00\x00\x00')

        def jne_near(self, name):
            va = self.cur_va()
            self.fixups.append((len(self.code), va, name, 'jcc_near'))
            self.emit(b'\x0f\x85\x00\x00\x00\x00')

        def jmp_short(self, name):
            va = self.cur_va()
            self.fixups.append((len(self.code), va, name, 'jmp_short'))
            self.emit(b'\xeb\x00')

        def je_short(self, name):
            va = self.cur_va()
            self.fixups.append((len(self.code), va, name, 'jcc_short'))
            self.emit(b'\x74\x00')

        def jne_short(self, name):
            va = self.cur_va()
            self.fixups.append((len(self.code), va, name, 'jcc_short'))
            self.emit(b'\x75\x00')

        def resolve(self):
            for offset, va, name, kind in self.fixups:
                target = self.labels[name]
                if kind in ('jmp_short', 'jcc_short'):
                    disp = target - (va + 2)
                    assert -128 <= disp <= 127, f"Short jump to {name} out of range ({disp})"
                    self.code[offset + 1] = disp & 0xff
                elif kind == 'jmp_near':
                    disp = target - (va + 5)
                    self.code[offset + 1:offset + 5] = struct.pack('<i', disp)
                elif kind == 'jcc_near':
                    disp = target - (va + 6)
                    self.code[offset + 2:offset + 6] = struct.pack('<i', disp)

    asm = Assembler(func_va)

    # Prologue (exact original)
    asm.emit(b'\x48\x89\x5c\x24\x08')             # mov [rsp + 8], rbx
    asm.emit(b'\x48\x89\x6c\x24\x18')             # mov [rsp + 0x18], rbp
    asm.emit(b'\x56')                             # push rsi
    asm.emit(b'\x57')                             # push rdi
    asm.emit(b'\x41\x54')                         # push r12
    asm.emit(b'\x41\x56')                         # push r14
    asm.emit(b'\x41\x57')                         # push r15
    asm.emit(b'\x48\x81\xec\x50\x02\x00\x00')     # sub rsp, 0x250

    # Stack cookie
    asm.lea_rip(b'\x48\x8b\x05', cookie_va)       # mov rax, [rip + cookie]
    asm.emit(b'\x48\x33\xc4')                     # xor rax, rsp
    asm.emit(b'\x48\x89\x84\x24\x40\x02\x00\x00') # mov [rsp + 0x240], rax

    # Load arguments into callee-saved registers
    asm.emit(b'\x48\x8b\xb4\x24\xb8\x02\x00\x00') # mov rsi, [rsp + 0x2b8] (out_speaker_len)
    asm.emit(b'\x45\x33\xe4')                     # xor r12d, r12d
    asm.emit(b'\x4c\x8b\xbc\x24\xa0\x02\x00\x00') # mov r15, [rsp + 0x2a0] (dialogue_utf8)
    asm.emit(b'\x48\x8b\xda')                     # mov rbx, rdx           (out_buf)
    asm.emit(b'\x48\x8b\xac\x24\xa8\x02\x00\x00') # mov rbp, [rsp + 0x2a8] (color_ptr)
    asm.emit(b'\x4c\x8b\xb4\x24\xb0\x02\x00\x00') # mov r14, [rsp + 0x2b0] (out_is_empty)

    # *out_speaker_len = 0 (then repurpose callee-saved rsi to hold valid speaker_hash or 0!)
    asm.emit(b'\x48\x85\xf6')                     # test rsi, rsi
    asm.je_short('skip_rsi')
    asm.emit(b'\x44\x89\x26')                     # mov [rsi], r12d
    asm.label('skip_rsi')

    # Compute valid speaker hash into rsi (0 = no speaker):
    #   ([rcx + 0x22ec0] != 0) && (*r9 != 0) && (*r9 != SUBTITLE_CHARACTER_NONE)
    asm.emit(b'\x33\xf6')                         # xor esi, esi
    asm.emit(b'\x44\x39\xa1\xc0\x2e\x02\x00')     # cmp dword ptr [rcx + 0x22ec0], r12d
    asm.je_short('spk_checked')
    asm.emit(b'\x49\x8b\x11')                     # mov rdx, [r9]
    asm.emit(b'\x48\x85\xd2')                     # test rdx, rdx
    asm.je_short('spk_checked')
    asm.emit(b'\x48\xb8\xc4\x24\x52\xac\x55\x81\x07\xd4')  # movabs rax, 0xd4078155ac5224c4
    asm.emit(b'\x48\x39\xc2')                     # cmp rdx, rax
    asm.je_short('spk_checked')
    asm.emit(b'\x48\x8b\xf2')                     # mov rsi, rdx (valid speaker_hash!)
    asm.label('spk_checked')

    # STEP 1: WRITE DIALOGUE FIRST into out_buf (rbx) via utf8_to_utf16_va
    # (For eng/fre slots, layout_text_va always returns false and falls straight through to utf8_to_utf16_va)
    asm.emit(b'\xba\x00\x10\x00\x00')             # mov edx, 0x1000
    asm.emit(b'\x45\x33\xc9')                     # xor r9d, r9d
    asm.emit(b'\x4d\x8b\xc7')                     # mov r8, r15
    asm.emit(b'\x4c\x89\x64\x24\x20')             # mov [rsp + 0x20], r12
    asm.emit(b'\x48\x8b\xcb')                     # mov rcx, rbx
    asm.call_va(utf8_to_utf16_va)

    # STEP 2: CHECK IsWhitespaceOrEmpty ON DIALOGUE ONLY (BEFORE SPEAKER!)
    # Eliminates empty/breath cues flashing a bare ":SPEAKER" on screen!
    asm.emit(b'\x48\x8b\xcb')                     # mov rcx, rbx
    asm.call_va(is_empty_va)
    asm.emit(b'\x4d\x85\xf6')                     # test r14, r14
    asm.je_short('skip_store_empty')
    asm.emit(b'\x41\x88\x06')                     # mov [r14], al
    asm.label('skip_store_empty')
    asm.emit(b'\x84\xc0')                         # test al, al
    asm.jne_near('epilogue')                      # if empty/whitespace, SKIP speaker and exit!

    # STEP 3: FORMAT SPEAKER (if rsi != 0)
    asm.emit(b'\x48\x85\xf6')                     # test rsi, rsi
    asm.je_near('epilogue')
    asm.emit(b'\x48\x8b\xd6')                     # mov rdx, rsi (speaker_hash)
    asm.emit(b'\x45\x33\xc0')                     # xor r8d, r8d
    asm.lea_rip(b'\x48\x8d\x0d', db_ptr_va)       # lea rcx, [rip + db_ptr]
    asm.call_va(lookup_speaker_va)
    asm.emit(b'\x4c\x8b\xc0')                     # mov r8, rax
    asm.emit(b'\x48\x85\xc0')                     # test rax, rax
    asm.je_near('epilogue')

    # Format UTF-8 speaker into [rsp + 0x40] (size 0xc0 = 192 bytes)
    asm.emit(b'\x48\x85\xed')                     # test rbp, rbp
    asm.je_short('no_color')
    asm.emit(b'\x48\x8b\xd5')                     # mov rdx, rbp
    asm.emit(b'\x48\x8d\x4c\x24\x30')             # lea rcx, [rsp + 0x30]
    asm.call_va(color_func_va)
    asm.emit(b'\x4c\x89\x44\x24\x20')             # mov [rsp + 0x20], r8
    asm.emit(b'\x48\x8d\x4c\x24\x40')             # lea rcx, [rsp + 0x40]
    asm.lea_rip(b'\x4c\x8d\x05', fmt1_va)         # lea r8, [rip + fmt1]
    asm.emit(b'\xba\xc0\x00\x00\x00')             # mov edx, 0xc0
    asm.emit(b'\x44\x8b\x08')                     # mov r9d, [rax]
    asm.emit(b'\x41\x0f\xc9')                     # bswap r9d
    asm.call_va(sprintf_va)
    asm.jmp_short('conv_spk')

    asm.label('no_color')
    asm.emit(b'\x4d\x8b\xc8')                     # mov r9, r8
    asm.emit(b'\x48\x8d\x4c\x24\x40')             # lea rcx, [rsp + 0x40]
    asm.lea_rip(b'\x4c\x8d\x05', fmt2_va)         # lea r8, [rip + fmt2]
    asm.emit(b'\xba\xc0\x00\x00\x00')             # mov edx, 0xc0
    asm.call_va(sprintf_va)

    # Convert UTF-8 speaker at [rsp + 0x40] -> UTF-16 at r15 = [rsp + 0x100] (max 0x90 wchars)
    asm.label('conv_spk')
    asm.emit(b'\x4c\x8d\xbc\x24\x00\x01\x00\x00') # lea r15, [rsp + 0x100]
    asm.emit(b'\x45\x33\xc9')                     # xor r9d, r9d
    asm.emit(b'\x4c\x89\x64\x24\x20')             # mov [rsp + 0x20], r12
    asm.emit(b'\x4c\x8d\x44\x24\x40')             # lea r8, [rsp + 0x40]
    asm.emit(b'\xba\x90\x00\x00\x00')             # mov edx, 0x90
    asm.emit(b'\x49\x8b\xcf')                     # mov rcx, r15
    asm.call_va(utf8_to_utf16_va)

    # Measure UTF-16 speaker byte length into r8 (r8 = spk_wchars * 2)
    asm.emit(b'\x45\x33\xc0')                     # xor r8d, r8d
    asm.label('len_spk')
    asm.emit(b'\x66\x47\x39\x24\x07')             # cmp word ptr [r15 + r8], r12w
    asm.je_short('len_spk_done')
    asm.emit(b'\x49\x83\xc0\x02')                 # add r8, 2
    asm.jmp_short('len_spk')
    asm.label('len_spk_done')
    asm.emit(b'\x4d\x85\xc0')                     # test r8, r8
    asm.je_short('epilogue')

    # STEP 4: INSERT SPEAKER BEFORE FIRST "<br>" (Line 1 top-right), OR AT END IF SINGLE-LINE!
    # Scan out_buf (rbx) to find first "<br>" (UTF-16LE qword 0x003e00720062003c) and null terminator
    asm.emit(b'\x33\xff')                         # xor edi, edi (ins_pos = NULL)
    asm.emit(b'\x48\xba\x3c\x00\x62\x00\x72\x00\x3e\x00')  # movabs rdx, 0x003e00720062003c ("<br>")
    asm.label('scan_loop')
    asm.emit(b'\x66\x44\x39\x23')                 # cmp word ptr [rbx], r12w
    asm.je_short('scan_done')
    asm.emit(b'\x48\x85\xff')                     # test rdi, rdi
    asm.jne_short('scan_next')
    asm.emit(b'\x48\x39\x13')                     # cmp qword ptr [rbx], rdx
    asm.jne_short('scan_next')
    asm.emit(b'\x48\x8b\xfb')                     # mov rdi, rbx (ins_pos = first "<br>")
    asm.label('scan_next')
    asm.emit(b'\x48\x83\xc3\x02')                 # add rbx, 2
    asm.jmp_short('scan_loop')

    asm.label('scan_done')
    asm.emit(b'\x48\x85\xff')                     # test rdi, rdi
    asm.emit(b'\x48\x0f\x44\xfb')                 # cmove rdi, rbx (if no "<br>", ins_pos = dial_end)

    # Shift tail [ins_pos .. dial_end] (inclusive of null terminator) right by r8 bytes
    asm.label('shift_loop')
    asm.emit(b'\x0f\xb7\x03')                     # movzx eax, word ptr [rbx]
    asm.emit(b'\x66\x42\x89\x04\x03')             # mov word ptr [rbx + r8], ax
    asm.emit(b'\x48\x3b\xdf')                     # cmp rbx, rdi
    asm.je_short('shift_done')
    asm.emit(b'\x48\x83\xeb\x02')                 # sub rbx, 2
    asm.jmp_short('shift_loop')

    # Copy r8 bytes of UTF-16 speaker from r15 ([rsp+0x100]) into rdi (ins_pos) via rep movsb (DF=0 by x64 ABI)
    asm.label('shift_done')
    asm.emit(b'\x4c\x89\xfe')                     # mov rsi, r15
    asm.emit(b'\x4c\x89\xc1')                     # mov rcx, r8
    asm.emit(b'\xf3\xa4')                         # rep movsb

    # EPILOGUE: Security cookie check & restore registers
    asm.label('epilogue')
    asm.emit(b'\x48\x8b\x8c\x24\x40\x02\x00\x00') # mov rcx, [rsp + 0x240]
    asm.emit(b'\x48\x33\xcc')                     # xor rcx, rsp
    asm.call_va(security_check_va)

    asm.emit(b'\x4c\x8d\x9c\x24\x50\x02\x00\x00') # lea r11, [rsp + 0x250]
    asm.emit(b'\x49\x8b\x5b\x30')                 # mov rbx, [r11 + 0x30]
    asm.emit(b'\x49\x8b\x6b\x40')                 # mov rbp, [r11 + 0x40]
    asm.emit(b'\x49\x8b\xe3')                     # mov rsp, r11
    asm.emit(b'\x41\x5f')                         # pop r15
    asm.emit(b'\x41\x5e')                         # pop r14
    asm.emit(b'\x41\x5c')                         # pop r12
    asm.emit(b'\x5f')                             # pop rdi
    asm.emit(b'\x5e')                             # pop rsi
    asm.emit(b'\xc3')                             # ret

    asm.resolve()
    print(f"  Generated hook code size: {len(asm.code)} bytes (max: {func_len} bytes)")
    assert len(asm.code) <= func_len, f"Code exceeded function length ({len(asm.code)} > {func_len})!"

    # Verify every single assembled instruction cleanly decodes via Capstone!
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    decoded = list(md.disasm(bytes(asm.code), func_va))
    decoded_len = sum(i.size for i in decoded)
    assert decoded_len == len(asm.code), f"Disassembly length mismatch: {decoded_len} != {len(asm.code)}"

    pad_len = func_len - len(asm.code)
    asm.code.extend(b'\xcc' * pad_len)
    return func_off, func_len, bytes(asm.code)

def patch_tlou_exe(exe_path: str, backup_path: str, save_hook_bin_paths: list[str] = None):
    print(f"Patching executable: {exe_path}...")
    if not os.path.exists(backup_path):
        import shutil
        shutil.copy2(exe_path, backup_path)
        print(f"Created backup at {backup_path}")

    with open(backup_path, "rb") as f:
        data = bytearray(f.read())

    # 1. Patch format strings in .rdata
    off_fmt1 = 0x2e35760
    new_fmt1 = b' <font color="#%08X">:%s</font>\x00'
    assert len(new_fmt1) == 32
    data[off_fmt1:off_fmt1+32] = new_fmt1
    print("  Patched colored speaker format string:  <font color=\"#%08X\">:%s</font>")

    off_fmt2 = 0x2e35780
    new_fmt2 = b' :%s\x00\x00\x00\x00'
    data[off_fmt2:off_fmt2+len(new_fmt2)] = new_fmt2
    print("  Patched uncolored speaker format string:  :%s")

    # 2. Patch function 0x141fe69e4 in .text (file offset 0x1fe5de4)
    func_off, func_len, hook_bytes = build_subtitle_hook_bytes(backup_path)
    data[func_off : func_off + func_len] = hook_bytes
    print(f"  Patched function at file offset {hex(func_off)}")

    if save_hook_bin_paths:
        for hp in save_hook_bin_paths:
            os.makedirs(os.path.dirname(hp), exist_ok=True)
            with open(hp, "wb") as hf:
                hf.write(hook_bytes)
            print(f"  Saved func_hook.bin -> {hp}")

    # 3. Disable per-glyph black outline text (Material 0x1f -> Material 0x1e)
    off_outline1 = 0x505078
    assert data[off_outline1:off_outline1+2] in (b'\x75\x17', b'\xeb\x17'), f"Unexpected bytes at 0x505078: {data[off_outline1:off_outline1+2].hex()}"
    data[off_outline1] = 0xeb
    print("  Patched outline check 1 at 0x505078 (75 17 -> eb 17)")

    off_outline2 = 0x21f5567
    assert data[off_outline2:off_outline2+2] in (b'\x75\x09', b'\xeb\x09'), f"Unexpected bytes at 0x21f5567: {data[off_outline2:off_outline2+2].hex()}"
    data[off_outline2] = 0xeb
    print("  Patched outline check 2 at 0x21f5567 (75 09 -> eb 09)")

    with open(exe_path, "wb") as f:
        f.write(data)
    print(f"Successfully saved patched executable: {exe_path}")

if __name__ == "__main__":
    base = r"c:\Users\SlouMa\Desktop\tlou1"
    patch_tlou_exe(
        r"E:\The Last of Us\tlou-i.exe",
        os.path.join(base, "backup", "tlou-i.exe"),
        save_hook_bin_paths=[
            os.path.join(base, "tools", "mod_data", "func_hook.bin"),
            os.path.join(base, "nexus_package", "mod_data", "func_hook.bin"),
        ],
    )
