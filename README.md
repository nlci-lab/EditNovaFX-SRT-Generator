# USFM to SRT Converter

Convert USFM Bible files + timing data to SRT subtitle format for video generation.

## ✨ Features

- ✅ **Standalone EXE** - Build once, run anywhere (no Python needed on user machines)
- ✅ **Pure Python** - No external dependencies for runtime
- ✅ **Batch Processing** - Convert entire books (all chapters) at once
- ✅ **Combined Output** - Merge all chapters into one SRT file
- ✅ **Clean Text Extraction** - Removes footnotes, cross-references, and USFM markers
- ✅ **Automatic Segmentation** - Splits verses based on timing and separators
- ✅ **Section Headings** - Includes section titles from `\s` markers
- ✅ **Chapter-Specific** - Parses only the target chapter from timing file
- ✅ **Unicode Support** - Handles Devanagari and other complex scripts
- ✅ **Standard SRT** - Compatible with all video editing software
- ✅ **Fast** - Processes chapters in seconds

## 🚀 Quick Start

### Option 1: Use the Standalone EXE (Recommended for end users)
```bash
# Download or build the EXE, then run:
usfm-to-srt.exe 42MRKsnd.SFM C01-01-MRK-01-timing.txt
# Output: 42MRKsnd.srt
```

### Option 2: Use Python Script (For developers)
```bash
python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt
# Output: 42MRKsnd.srt
```

### Build Your Own EXE
```bash
# Run the automated build script
.\build.bat

# Or manually:
pip install pyinstaller
pyinstaller --onefile --name usfm-to-srt --console usfm_to_srt.py

# Output: dist\usfm-to-srt.exe
```

### Test the Converter
```bash
python test_srt_converter.py
```

## 📋 Input Files

### USFM File (`*.SFM`)
Standard USFM 3.x format Bible text file containing:
- Book identification (`\id`, `\h`, `\toc`)
- Chapter markers (`\c`)
- Verse markers (`\v`)
- Section headings (`\s`, `\s1`, `\s2`)
- Poetry/paragraphs (`\q1`, `\q2`, `\p`, `\m`)
- Footnotes (`\f`) and cross-references (`\x`) - automatically removed

### Timing File (`*-timing.txt`)
Tab-delimited file with audio timing data:
```
\id MRK
\c 1
\level phrase
\separators . ? ! : ; ,
7.960	10.700	s1
10.700	15.540	1
15.540	18.820	2a
18.820	19.840	2b
```

**Format:**
- `start_time` (seconds)
- `end_time` (seconds)
- `segment_id` (verse number + optional letter, or section marker)

## 📊 Output Format

### SRT Subtitle File
Standard SRT format compatible with all video editors:
```srt
1
00:00:07,960 --> 00:00:10,699
यूहन्ना बपतिस्मा डि॒यण वारे जो प्रचार करण

2
00:00:10,699 --> 00:00:15,539
परमेश्वरअ जे पुटअ येशुअ मसीहअ जे बारे में खुशखबरीअ जी शुरूआत।

3
00:00:15,539 --> 00:00:18,820
यशायाह भविष्यवक्‍ता जी किताबअ में भविष्यवाणी लिख्यल आहे,
```

## 📖 Usage Examples

### Single Chapter Conversion

**Using the Standalone EXE:**
```bash
# Convert single chapter
usfm-to-srt.exe 42MRKsnd.SFM C01-01-MRK-01-timing.txt

# Specify output file
usfm-to-srt.exe 42MRKsnd.SFM C01-01-MRK-01-timing.txt mark-chapter1.srt

# View help
usfm-to-srt.exe
```

**Using Python Script:**
```bash
# Convert single chapter
python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt

# Specify output file
python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt mark-chapter1.srt

# View help
python usfm_to_srt.py
```

### Batch Processing (Entire Book)

**Process all chapters separately:**
```bash
# EXE version
usfm-to-srt.exe 42MRK.SFM ./timing_files/ ./output/

# Python version
python usfm_to_srt.py 42MRK.SFM ./timing_files/ ./output/
```

This will:
- Find all `.txt` timing files in `./timing_files/` folder
- Process each chapter separately
- Output: `42MRK_ch1.srt`, `42MRK_ch2.srt`, `42MRK_ch3.srt`, etc.

**Combine all chapters into one SRT:**
```bash
# EXE version
usfm-to-srt.exe 42MRK.SFM ./timing_files/ ./output/ --combined

# Python version
python usfm_to_srt.py 42MRK.SFM ./timing_files/ ./output/ --combined
```

This will:
- Process all chapters
- Merge into single SRT file: `42MRK_complete.srt`
- Subtitle numbers continue sequentially across chapters

### Batch Processing Examples

**Example folder structure:**
```
project/
├── 42MRK.SFM                    # USFM file (whole book)
└── timing_files/
    ├── C01-01-MRK-01-timing.txt  # Chapter 1
    ├── C02-01-MRK-02-timing.txt  # Chapter 2
    ├── C03-01-MRK-03-timing.txt  # Chapter 3
    └── ...                       # More chapters
```

**Convert all chapters:**
```bash
python usfm_to_srt.py 42MRK.SFM timing_files/ output/
```

**Output:**
```
output/
├── 42MRK_ch1.srt     # Chapter 1 subtitles
├── 42MRK_ch2.srt     # Chapter 2 subtitles
├── 42MRK_ch3.srt     # Chapter 3 subtitles
└── ...
```

**Combined output:**
```bash
python usfm_to_srt.py 42MRK.SFM timing_files/ output/ --combined
```

**Output:**
```
output/
└── 42MRK_complete.srt  # All chapters in one file
```

## 🏗️ Building the EXE

### Automated Build (Recommended)
```bash
.\build.bat
```

This will:
1. Install PyInstaller
2. Test the Python script
3. Build the standalone EXE
4. Test the EXE
5. Output: `dist\usfm-to-srt.exe` (~8-12 MB)

### Manual Build
```bash
# Install PyInstaller
pip install pyinstaller

# Build EXE
pyinstaller --onefile --name usfm-to-srt --console usfm_to_srt.py

# Find your EXE
# Location: dist\usfm-to-srt.exe
```

### Distribution
The compiled EXE is:
- **Standalone** - No Python needed on user machines
- **Portable** - Copy and run anywhere on Windows
- **Small** - ~8-12 MB (Python + script bundled)
- **Compatible** - Windows 7/8/10/11

Tab-delimited with these columns:
- **Book** - Book code (e.g., MRK)
## 🔧 How It Works

### 1. Parse Timing File
- Extracts chapter number
- Reads timing entries (start, end, segment_id)
- Extracts separators for text segmentation

### 2. Parse USFM File
- Targets specific chapter from timing file
- Extracts verse text and section headings
- Removes footnotes (`\f + ... \f*`)
- Removes cross-references (`\x + ... \x*`)
- Strips all USFM markers

### 3. Segment Verses
- Splits verses with multiple segments (1a, 1b, 1c)
- Uses separators: `. ? ! : ; ,`
- Matches segments to timing entries

### 4. Generate SRT
- Creates standard SRT format
- Converts seconds to `HH:MM:SS,mmm` format
- Preserves original timing file order
- Includes section headings

## 📝 Text Cleaning

The converter automatically removes:
- ❌ Footnotes: `\f + \fr ... \ft ... \f*`
- ❌ Cross-references: `\x + \xo ... \xt ... \x*`
- ❌ Book names in intro: `\bk ... \bk*`
- ❌ Reference markers: `\r (Matthew 3:1-12; ...)`
- ❌ Introduction sections: `\imt`, `\im`, `\is`, `\io`
- ❌ All USFM tags: `\v`, `\q1`, `\p`, etc.

Keeps only:
- ✅ Actual verse text
- ✅ Section heading text
- ✅ Unicode characters (Devanagari, etc.)

## 🧪 Testing

### Run Test Suite
```bash
python test_srt_converter.py
```

### Manual Test
```bash
python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt test.srt
```

### Verify Output
Open the generated `.srt` file in:
- Any text editor (check format)
- VLC Media Player (test with video)
- Video editing software (Premiere, DaVinci Resolve, etc.)

## 🎬 Integration with Video Generation

This tool is designed for integration with C# video generation applications:

**Workflow:**
1. User provides: USFM file + MP3 audio + timing file
2. Generate SRT using either:
   - **Option A (Recommended):** `usfm-to-srt.exe book.SFM timing.txt` (no Python needed)
   - **Option B:** `python usfm_to_srt.py book.SFM timing.txt` (requires Python)
3. C# app combines: MP3 + SRT → Video with subtitles
4. Output: Video with synchronized Bible text

### Requirements for C# Integration
- **Use the EXE** (recommended - no dependencies on user machines)
- Or use Python script (requires Python installed)
- Call via `Process.Start()` from C#
- Capture exit codes: 0 = success, 1 = error

See `C#-INTEGRATION-GUIDE.md` for detailed integration examples with both EXE and Python approaches.

## 📁 File Structure

```
usfm-converter/
├── usfm_to_srt.py           # Main converter script
├── test_srt_converter.py    # Test script
├── build.bat                # Build EXE script
├── requirements.txt         # Build dependencies (PyInstaller)
├── README.md                # This file
├── C#-INTEGRATION-GUIDE.md  # C# integration guide
├── README.md                # This file
├── C#-INTEGRATION-GUIDE.md  # C# integration guide
├── 42MRKsnd.SFM            # Sample USFM file
├── C01-01-MRK-01-timing.txt # Sample timing file
└── .gitignore              # Git ignore rules
```

## 🐛 Troubleshooting

### Issue: Cross-references still showing
- **Solution:** Check USFM file format - may use non-standard markers

### Issue: Verse text missing
- **Solution:** Verify chapter number in timing file matches USFM

### Issue: Incorrect segmentation
- **Solution:** Adjust separators in timing file header

### Issue: Unicode not displaying
- **Solution:** Ensure file saved as UTF-8 encoding

## 🚀 Future Enhancements

Potential features to add:
- [ ] Automatic segment merging (min duration/character thresholds)
- [ ] Batch processing (multiple chapters)
- [ ] GUI interface
- [ ] PyInstaller build to standalone EXE
- [ ] Support for verse ranges (1-2, 3-4)
- [ ] Custom separator configuration

## 📄 License

This project is provided as-is for Bible translation and video generation projects.

## 🤝 Contributing

Contributions welcome! Please test thoroughly with your USFM files before submitting changes.

## 📧 Support

For issues or questions about the converter, check:
1. Verify input file formats match examples
2. Test with provided sample files first
3. Check Python version (3.7+ required)

- **PyInstaller**: https://pyinstaller.org/

## 📞 Support

For issues with:
- **This converter**: Check GitHub issues or contact your developer
- **USFM grammar**: https://github.com/Bridgeconn/usfm-grammar/issues
- **USFM format**: https://ubsicap.github.io/usfm/

---

**Ready to build?** Run `build.bat` and you'll have your standalone EXE in under 5 minutes! 🚀
