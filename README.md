<div align="center">

# 🌿 The Last of Us Part I (PC) — Arabic Localization & Reverse Engineering Suite
### تعريب لعبة ذا لاست أوف أس الجزء الأول للكمبيوتر (النسخة الكاملة v1.2.0)

[![Latest Release](https://img.shields.io/github/v/release/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod?style=for-the-badge&color=brightgreen)](https://github.com/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod/total?style=for-the-badge&color=blue)](https://github.com/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod/releases)
[![Platform](https://img.shields.io/badge/Platform-Windows%20PC%20(x86__64)-0078D6?style=for-the-badge&logo=windows)](https://store.steampowered.com/app/1888930/The_Last_of_Us_Part_I/)
[![Engine](https://img.shields.io/badge/Engine-Naughty%20Dog%20Text2-red?style=for-the-badge)]()
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

**Complete pure-native Arabic localization mod (`20,006` dialogue lines + `28,146` systemic entries + `614` notes) and open-source reverse-engineering suite for *The Last of Us Part I* (PC).**

<p>
  <a href="https://github.com/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod/releases/latest"><strong>⬇ Download v1.2.0 Installer</strong></a>
  &nbsp;·&nbsp;
  <a href="#-whats-new-in-v120">What's New (v1.2.0)</a>
  &nbsp;·&nbsp;
  <a href="#-in-game-translation-screenshots">Screenshots</a>
  &nbsp;·&nbsp;
  <a href="#-the-technical-deep-dive">Technical Deep Dive</a>
  &nbsp;·&nbsp;
  <a href="#-installation-guide--طريقة-التثبيت">Installation</a>
</p>

</div>

---

## 📖 Table of Contents
1. [Overview | نبذة عن المشروع](#-overview--نبذة-عن-المشروع)
2. [What's New in v1.2.0](#-whats-new-in-v120)
3. [Key Features](#-key-features)
4. [In-Game Translation Screenshots](#-in-game-translation-screenshots)
5. [The Technical Deep Dive](#-the-technical-deep-dive)
   - [1. The 1-Pixel Cursive Seam Problem & Material `0x1f` Bypass](#1-the-1-pixel-cursive-seam-problem--material-0x1f-bypass)
   - [2. Adobe Type 2 CFF CharString Engineering & `FtAlloc` Limits](#2-adobe-type-2-cff-charstring-engineering--ftalloc-limits)
   - [3. x86_64 Executable Patching & RTL Subtitle Hook](#3-x86_64-executable-patching--rtl-subtitle-hook)
   - [4. Dual-Slot Persistence Architecture (Steam API Bypass)](#4-dual-slot-persistence-architecture-steam-api-bypass)
   - [5. High-Speed PSARC Stream Injection via Oodle Kraken](#5-high-speed-psarc-stream-injection-via-oodle-kraken)
   - [6. Standalone 1-Click Installer](#6-standalone-1-click-installer)
6. [Tool Catalog & Repository Structure](#-tool-catalog--repository-structure)
7. [Installation Guide | طريقة التثبيت](#-installation-guide--طريقة-التثبيت)
8. [Building from Source](#-building-from-source)
9. [FAQ & Troubleshooting](#-faq--troubleshooting)
10. [Credits & Legal](#-credits--legal)

---

## 🌟 Overview | نبذة عن المشروع

*The Last of Us Part I* on PC runs on Naughty Dog's proprietary engine featuring a custom vector text subsystem (**`Text2`**). The PC release ships without native Arabic text shaping, right-to-left (RTL) dialogue formatting, or Arabic glyphs in its primary font assets.

This repository delivers both:
- **A studio-quality Arabic localization mod** for players (1-click install, ~30-second Oodle stream patch, automatic backup & restore).
- **A complete open-source reverse-engineering toolkit** covering x86-64 binary patching, Adobe Type 2 CFF glyph synthesis, `Text2` string-table serialization, and in-place 6.3 GB PSARC Oodle Kraken stream injection.

<div dir="rtl">

**تعريب احترافي وكامل للعبة The Last of Us Part I (ذا لاست أوف أس الجزء الأول)** على الكمبيوتر (PC)، مبني بهندسة عكسية كاملة لمحرك Naughty Dog لحل مشاكل تقطع الحروف العربية، والتفاف الأسطر المقلوب، وقيود ذاكرة الخطوط (`Text2::FtAlloc`)، مع مثبت فوري بضغطة واحدة وحفظ نسخة احتياطية تلقائية.

</div>

---

## 🆕 What's New in v1.2.0

| Improvement | Impact |
| :--- | :--- |
| **Studio-Quality Arabic Overhaul** | Rewrote all **20,006 unique dialogue lines** (story + combat/ambient) and **614 in-game letters/notes** into natural, cinematic Arabic with a unified *The Last of Us* glossary. |
| **100% Systemic Subtitle Coverage** | Translated all **28,146** previously missing combat/ambient systemic entries, plus 152 missed story lines and 40 missed notes — zero leftover English subtitles. |
| **Top-to-Bottom RTL Line Wrapping** | Pre-wrapped long multi-line subtitles at word boundaries with `<br>` and explicit RTL base direction (`base_dir='R'`) so conversations read naturally top-to-bottom. |
| **Rebuilt x86-64 Subtitle Hook** | Skips empty/breath cues (eliminating bare `:SPEAKER` flashes), respects the *Subtitle Names* toggle, and places speaker tags cleanly on **Line 1 (top-right)**. |
| **Native 23 KB C# Installer** | Replaced PyInstaller with a lightweight native .NET executable — instant startup, zero temp extraction, zero PyInstaller false positives, and automatic game discovery across `C:`, `D:`, `E:`, and Steam libraries. |

---

## ✨ Key Features

- **Pristine Narrative & Dialogue Subtitles**: Full cinematic and gameplay subtitles rendered in continuous cursive Arabic script with zero 1-pixel letter seams.
- **100% Systemic & Combat Subtitles**: Enemy callouts, background dialogue, ambient barks, and companion reactions completely localized.
- **In-Game Document & Letter Reader**: All 614 notes, letters, diary entries, and paper artifacts fully translated when pressing the in-game **Read** button.
- **Clean English UI & Menus Preserved**: Main menus, HUD, options, weapon wheel, and backpack remain untouched English to prevent UI clipping or layout corruption.
- **Dual-Slot Persistence (Steam API Safe)**: Localizes both `eng` and `fre` slots so Steam's `GetCurrentGameLanguage()` never resets subtitles back to English on restart.
- **Sub-Second 1-Click Installer**: Automatic backup (`.orig_bak`), 30-second in-place `core.psarc` patching, and 1-click clean restore.

---

## 📸 In-Game Translation Screenshots

Running on PC at 1440p — showcasing dialogue subtitles, systemic barks, and in-game document reader translations:

| 🎬 Narrative & Cutscene Subtitles | 📜 In-Game Document & Note Reader |
| :---: | :---: |
| <img src="screenshots/Screenshot%20(472).png" alt="Narrative Dialogue in Arabic" width="480"> | <img src="screenshots/Screenshot%20(471).png" alt="In-Game Document Reader in Arabic" width="480"> |
| *Seamless Arabic cursive dialogue rendering* | *Full document reading mode translated to Arabic* |

| 🗣️ Environmental & Ambient Dialogue | 🎮 Prologue & Gameplay Subtitles |
| :---: | :---: |
| <img src="screenshots/Screenshot%20(473).png" alt="Ambient Combat Dialogue in Arabic" width="480"> | <img src="screenshots/Screenshot%202026-10-25%20151235.png" alt="Prologue Subtitles in Arabic" width="480"> |
| *Combat and systemic speech in Arabic* | *RTL alignment and crisp vector font rendering* |

| 🌆 Full Scene In-Game Subtitle Presentation |
| :---: |
| <img src="screenshots/Screenshot%202026-10-25%20155429.png" alt="Full Scene Gameplay Arabic Subtitles" width="960"> |
| *Flawless presentation, accurate pacing, and unbroken cursive letter shaping across all gameplay scenarios* |

---

## 🔬 The Technical Deep Dive

### 1. The 1-Pixel Cursive Seam Problem & Material `0x1f` Bypass

| ❌ Before (Broken Cursive Seams) | ✅ After (Seamless Continuous Arabic) |
| :---: | :---: |
| <img src="screenshots/seam_issue_before.png" alt="Broken Seams Before Fix" width="280"> | <img src="screenshots/seam_issue_fixed.png" alt="Seamless After Fix" width="280"> |
| *Material `0x1f` dilated outline quads stamping over preceding letter tails.* | *Material `0x1e` solid vector fill combined with +100 unit baseline overhangs.* |

#### Root Cause
Decompilation of Naughty Dog's `Text2` renderer revealed two internal text shader materials:
- **Material `0x1f`**: Stroked/outlined text (draws per-glyph dilated black border quads).
- **Material `0x1e`**: Solid vector fill text (clean vector geometry without dilated borders).

Because glyphs are rendered sequentially, Material `0x1f` stamps glyph $i+1$'s black border directly over glyph $i$'s connecting white baseline tail, slicing every cursive Arabic join with a 1-to-2-pixel vertical black seam.

#### Binary Patch (`tlou-i.exe`)
```asm
; Check 1 at offset 0x505078
83 f9 01          cmp ecx, 1
75 xx             jne skip
80 3d xx xx xx xx cmp byte ptr [rel flag], 0
75 17             jne set_material_1f      ; <-- PATCH: 75 17 -> eb 17 (jmp)
c7 43 30 1f 00... mov dword ptr [rbx+30h], 1fh

; Check 2 at offset 0x21f5567
80 3d xx xx xx xx cmp byte ptr [rel flag], 0
75 09             jne set_material_1f      ; <-- PATCH: 75 09 -> eb 09 (jmp)
c7 43 30 1f 00... mov dword ptr [rbx+30h], 1fh
```
Forcing Material `0x1e` allows overlapping `+100` design-unit baseline overhangs to fuse seamlessly with 100% mathematical continuity.

---

### 2. Adobe Type 2 CFF CharString Engineering & `FtAlloc` Limits

Naughty Dog's font subsystem allocates fixed-size memory pools (`Text2::FtAlloc`) on startup. Injecting full Arabic OTF/TTF fonts triggers heap exhaustion before the main menu loads:
- **Hard Constraint**: `DINPro-Regular.otf` and `DINPro-Medium.otf` must stay under **135 KB** (`CFF ` table $\le 85\text{ KB}$).
- **Hard Constraint**: `HelveticaNeueBold.ttf` remains untouched to protect UI layouts.

Our glyph synthesizer (`tools/patch_fonts_clean.py`):
1. **Strict Subsetting**: Scans all localized strings and extracts only the exact Arabic Presentation Forms-B (`0xFE70`–`0xFEFD`) and glyphs actively used in-game.
2. **Type 2 CFF Curves**: Converts donor Google Noto Sans Arabic outlines into subroutinized Adobe Type 2 CharStrings via `T2CharStringPen`.
3. **Left-Anchor Clamping**: Clamps left-side bearings of left-connecting glyphs to $x = 0$ ($lsb = 0$).
4. **Right Baseline Overhang**: Extends connecting right baseline tails by `+100` design units ($x_{\max} = \text{width} + 100$) so adjacent glyphs bridge cleanly across any kerning.

```text
+-----------------------------------------------------------+
| Glyphs Subsetting & Tail Extension Pipeline               |
|                                                           |
|  [Donor Glyphs] -> [Bidi Analysis] -> [Type 2 Pen]        |
|                            |                              |
|                            v                              |
|   lsb = 0  <------- [Glyph Body] -------> +100 units      |
|  (Left Anchor)                         (Right Overhang)   |
+-----------------------------------------------------------+
```

---

### 3. x86_64 Executable Patching & RTL Subtitle Hook

In English, subtitles format as `<Speaker>: <Dialogue>`; in RTL Arabic, they must render as `<Dialogue> :<Speaker>` with speaker tags anchored to **Line 1 (top-right)**.

1. **Format String Patching (`.rdata`)**:
   - `0x2e35760`: `<font color="#%08X">%s:</font>` $\longrightarrow$ ` <font color="#%08X">:%s</font>`
   - `0x2e35780`: `%s:` $\longrightarrow$ ` :%s`
2. **Custom x86_64 Hook (`0x141fe69e4`, file offset `0x1fe5de4`)**:
   - Preserves ABI registers and stack alignment (`sub rsp, 0x250`).
   - Skips empty/breath cues so bare `:SPEAKER` tags never flash on screen.
   - Respects the in-game *Subtitle Names* setting and places colored speaker tags (`#%08X`) cleanly on Line 1.
   - Invokes the native line-wrap routine (`0x141fe81dc`).

---

### 4. Dual-Slot Persistence Architecture (Steam API Bypass)

On launch, the engine calls `SteamApps()->GetCurrentGameLanguage()` and resets the active slot to `eng` if Steam is set to English. Deploying identical compiled payloads to **both** `eng` and `fre` slots (`text2/{eng,fre}.{common,subtitles,subtitles-systemic}`) guarantees persistent Arabic subtitles and notes on every boot regardless of Steam locale.

---

### 5. High-Speed PSARC Stream Injection via Oodle Kraken

Repacking the monolithic 6.3 GB `core.psarc` normally takes 10+ minutes and 15+ GB of scratch disk space. Our in-place stream injector (`tools/psarc_injector.py` + native C# injector):
1. Parses the existing TOC and recalculates block counts only for modified entries.
2. Compresses updated text/font payloads via the game's native `oo2core_9_win64.dll` (Oodle Kraken, Level Normal).
3. Streams untouched archive blocks directly from source to destination with **zero decompression**.
4. Rewinds to `0x0` and writes the finalized 32-byte header and TOC.

> ⚡ **Result**: Full 6.3 GB `core.psarc` injection completes in **under 30 seconds**.

---

### 6. Standalone 1-Click Installer

- **v1.2.0 Native C# Installer (~23 KB)**: Instant launch, zero PyInstaller extraction overhead, automatic detection across `C:`, `D:`, `E:`, and Steam libraries, plus native Windows folder browser fallback.
- **Automated Backup & Restore**: Backs up `tlou-i.exe` and `core.psarc` as `.orig_bak` before patching, enabling instant 1-click uninstall.

---

## 🛠 Tool Catalog & Repository Structure

```text
The-Last-of-Us-Part-I-Arabic-Mod/
├── LICENSE                             # MIT License
├── README.md                           # Documentation & reverse-engineering writeup
├── requirements.txt                    # Python dependencies (fonttools, arabic-reshaper, python-bidi, pefile, capstone)
├── NotoSansArabic-{Regular,Medium,Bold}.ttf  # Google Noto Sans Arabic donor fonts
├── mod_files/text2/                    # Compiled binary string tables (eng/fre common, subtitles, systemic)
├── extracted/                          # Source JSON translations (20,006 dialogue lines + 614 notes)
├── orig_fonts/                         # Original game font templates (DINPro CFF, HelveticaNeue)
├── screenshots/                        # 1440p in-game & before/after seam-fix captures
├── nexus_package/                      # Release notes & Nexus Mods description
└── tools/                              # Complete Python & x86-64 reverse-engineering pipeline
    ├── psarc.py                        # PSARC archive reader & unpacker
    ├── psarc_injector.py               # Fast in-place Oodle Kraken PSARC stream injector
    ├── patch_fonts_clean.py            # Type 2 CFF CharString synthesizer & +100 overhang builder
    ├── patch_exe.py                    # Dynamic x86_64 executable patcher (Material 0x1e + RTL hook)
    ├── assemble_patch.py               # x86_64 subtitle hook assembler
    ├── bidi_engine.py                  # Arabic BiDi reshaping with XML/tag protection & <br> wrapping
    ├── text_packer.py                  # Low-level Naughty Dog Text2 binary serializer
    ├── build_mod_files.py              # End-to-end string table compiler
    ├── translate_subtitles.py          # Dialogue & systemic subtitle builder
    ├── translate_notes.py              # In-game document & letter builder
    ├── install_mod.py / uninstall_mod.py
    └── nexus_installer_main.py         # Python CLI installer source
```

---

## 🚀 Installation Guide | طريقة التثبيت

### 🇬🇧 For Players (1-Click Install)

1. Download **`The_Last_of_Us_Part_I_Arabic_Mod_v1.2.0.zip`** from [**Releases**](https://github.com/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod/releases/latest).
2. Extract the archive and run the installer (place it anywhere or inside your game folder where `tlou-i.exe` lives).
3. Select **`[1] Install Arabic Localization Mod`** — the installer auto-detects your game folder, backs up `tlou-i.exe` and `core.psarc`, and applies the patch in **~30 seconds**.
4. Launch *The Last of Us Part I* — Arabic subtitles and notes are active immediately!

<div dir="rtl">

### 🇸🇦 للاعبين (تثبيت بضغطة واحدة)

1. حمّل ملف **`The_Last_of_Us_Part_I_Arabic_Mod_v1.2.0.zip`** من صفحة [**الإصدارات (Releases)**](https://github.com/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod/releases/latest).
2. فك الضغط وشغّل أداة التثبيت (`Installer`).
3. اختر **`[1] Install Arabic Localization Mod`** — ستكتشف الأداة مجلد اللعبة تلقائياً، وتأخذ نسخة احتياطية من الملفات الأصلية، وتثبّت التعريب خلال ~30 ثانية.
4. شغّل اللعبة واستمتع بالترجمة العربية الكاملة للحوارات والوثائق والرسائل فوراً!

</div>

---

## 💻 Building from Source

```powershell
# 1. Clone the repository & install Python dependencies
git clone https://github.com/Mohamed-Moslem-Allouch/The-Last-of-Us-Part-I-Arabic-Mod.git
cd The-Last-of-Us-Part-I-Arabic-Mod
pip install -r requirements.txt

# 2. Rebuild subsetted CFF Arabic fonts (+100 baseline overhang)
python tools/patch_fonts_clean.py

# 3. Compile Arabic Text2 binary string tables
python tools/build_mod_files.py

# 4. Patch tlou-i.exe (Material 0x1e + RTL speaker hook)
python tools/patch_exe.py
```

---

## ❓ FAQ & Troubleshooting

<details>
<summary><strong>Does this change menus to Arabic or keep them in English?</strong></summary>

Menus, HUD, weapon wheel, and backpack stay in crisp English to avoid UI overflow, while **100% of narrative subtitles, systemic combat/ambient dialogue, and all 614 in-game letters/notes** are in native Arabic.

</details>

<details>
<summary><strong>Will Steam updates or language settings revert my subtitles to English?</strong></summary>

Steam's locale query will not revert subtitles thanks to Dual-Slot Persistence (`eng` + `fre`). If a future official game update overwrites `tlou-i.exe` or `core.psarc`, simply re-run the installer.

</details>

<details>
<summary><strong>How do I cleanly uninstall the mod?</strong></summary>

Run the installer and choose the **Uninstall / Restore** option to restore your `.orig_bak` backups, or verify game file integrity via Steam / Epic Games.

</details>

---

## 📜 Credits & Legal

- **Mod Author & Reverse Engineering**: [**Mohamed Moslem Allouch**](https://github.com/Mohamed-Moslem-Allouch)
- **Original Game & Engine**: Naughty Dog / PlayStation Publishing LLC.
- **Font Assets**: Google Noto Sans Arabic (SIL Open Font License).
- **Compression**: Epic Games Tools (RAD Game Tools) Oodle SDK.

Licensed under the [MIT License](LICENSE). All original game intellectual property belongs to Sony Interactive Entertainment and Naughty Dog.
