# USFM to SRT Converter

Convert USFM Bible files + timing data to SRT subtitle format for video generation.

## ✨ Features

- ✅ **Pure Python** - No external dependencies required
- ✅ **Clean Text Extraction** - Removes footnotes, cross-references, and USFM markers
- ✅ **Automatic Segmentation** - Splits verses based on timing and separators
- ✅ **Section Headings** - Includes section titles from `\s` markers
- ✅ **Chapter-Specific** - Parses only the target chapter from timing file
- ✅ **Unicode Support** - Handles Devanagari and other complex scripts
- ✅ **Standard SRT** - Compatible with all video editing software
- ✅ **Fast** - Processes chapters in seconds

## 🚀 Quick Start

### Basic Usage
```bash
python usfm_to_srt.py <usfm_file> <timing_file> [output_file]
```

### Example
```bash
python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt
# Output: 42MRKsnd.srt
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

### Convert Single Chapter
```bash
python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt
```

### Specify Output File
```bash
python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt mark-chapter1.srt
```

### View Help
```bash
python usfm_to_srt.py
```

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
2. Generate SRT: `python usfm_to_srt.py book.SFM timing.txt`
3. C# app combines: MP3 + SRT → Video with subtitles
4. Output: Video with synchronized Bible text

### Requirements for C# Integration
- Python installed (or bundle as EXE)
- Call via `Process.Start()` or similar
- Parse SRT output for video overlay

See `C#-INTEGRATION-GUIDE.md` for detailed integration examples.

## 📁 File Structure

```
usfm-converter/
├── usfm_to_srt.py           # Main converter script
├── test_srt_converter.py    # Test script
├── requirements.txt         # Python dependencies (empty - no deps!)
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
