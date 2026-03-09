# Release Notes - v0.1.1-alpha

**Release Date:** March 9, 2026  
**Tag:** v0.1.1-alpha

## Overview

This release adds significant batch processing capabilities to the USFM to SRT converter, enabling conversion of entire books with multiple chapter timing files. It also introduces a combined mode for creating single SRT files from all chapters.

## 🎯 Key Features

### Batch Processing
- **Process entire books:** Convert all chapters of a book at once by providing a folder of timing files
- **Glob pattern support:** Use wildcards to match specific timing files (e.g., `timing-files/C*-MRK-*`)
- **Automatic chapter detection:** Intelligently sorts timing files by chapter number
- **Individual output files:** Each chapter produces its own SRT file by default

### Combined Mode
- **Single SRT output:** Use the `--combined` flag to merge all chapters into one SRT file
- **Sequential numbering:** Subtitle counters continue across chapters for seamless playback
- **Whole-book conversions:** Perfect for creating complete book subtitle files

### Windows Compatibility
- **ASCII symbols:** Replaced Unicode emojis with ASCII equivalents for better console compatibility
- **UTF-8 BOM support:** Proper encoding handling for Windows console output
- **No UnicodeEncodeError:** Eliminates common Windows console errors

### Quality Improvements
- **Empty chapter warnings:** Alerts when timing files don't match USFM content
- **Better error messages:** Clear feedback for missing files and invalid inputs
- **Comprehensive test suite:** Added tests for single, batch, and combined modes

## 📦 Distribution

### Standalone Executable
A Windows standalone executable is now available with version number in filename:
- **File:** `usfm-to-srt-v0.1.1-alpha.exe`
- **Size:** ~7.7 MB
- **No dependencies:** Runs without Python installation

## 📖 Usage Examples

### Single Chapter (unchanged)
```bash
usfm-to-srt.exe 42MRK.SFM C01-01-MRK-01-timing.txt output/MRK-01.srt
```

### Batch Processing - Folder
```bash
usfm-to-srt.exe 42MRK.SFM mrk-timings/ output/
```

### Batch Processing - Glob Pattern
```bash
usfm-to-srt.exe 42MRK.SFM "mrk-timings/C*-MRK-*" output/
```

### Combined Mode - Single SRT for Entire Book
```bash
usfm-to-srt.exe 42MRK.SFM mrk-timings/ output/ --combined
```

## 🧪 Testing

All features have been tested with three Gospel books:
- **Matthew:** 28 chapters → 1,226 subtitles (420 KB combined)
- **Mark:** 16 chapters → 1,899 subtitles (296 KB combined)
- **Luke:** 24 chapters → 1,312 subtitles (612 KB combined)

Automated test suite includes:
- Single chapter conversion test
- Batch processing test (multiple files)
- Combined mode test (single merged output)

## 🔧 Technical Changes

### Modified Files
1. **usfm_to_srt.py** (~642 lines)
   - Added `VERSION = "0.1.1-alpha"` constant
   - Added `find_timing_files()` function for batch processing
   - Added `convert_batch()` function with combined mode support
   - Modified `SRTGenerator.generate()` with `start_counter` parameter
   - Replaced Unicode symbols with ASCII equivalents

2. **test_srt_converter.py** (~142 lines)
   - Added `test_batch_processing()` test
   - Added `test_combined_mode()` test
   - Enhanced test summary output

3. **build.bat** (~106 lines)
   - Added version extraction from Python file
   - Updated PyInstaller command to include version in filename
   - All references updated to use `%VERSION%` variable

4. **Documentation Updates**
   - Updated README.md with batch processing examples
   - Updated C#-INTEGRATION-GUIDE.md with native batch support
   - Updated CHANGELOG.md with v0.1.1-alpha changes

## 🐛 Fixes

- Fixed UnicodeEncodeError on Windows console (cp1252 encoding)
- Fixed empty output when timing files don't match USFM book
- Added warnings for empty chapters instead of silent failures

## 📋 Known Limitations

- Timing files must follow naming convention with chapter numbers
- Mixed book timing files in one folder will generate warnings
- Combined mode requires all timing files for sequential chapters

## 🚀 Next Steps

Potential future enhancements:
- Support for more flexible timing file naming patterns
- Progress bar for batch processing
- Validation mode to check timing file coverage
- Support for other subtitle formats (VTT, ASS)

## 📄 Installation

### Option 1: Standalone Executable (Recommended)
Download `usfm-to-srt-v0.1.1-alpha.exe` from the release assets.

### Option 2: Python Source
```bash
git clone <repository>
git checkout v0.1.1-alpha
python usfm_to_srt.py --help
```

## 🔗 Links

- **Commit:** 2989a15
- **Tag:** v0.1.1-alpha
- **Previous Release:** v0.1.0-alpha

## 👥 Contributors

- Enhanced batch processing implementation
- Windows compatibility improvements
- Comprehensive testing and documentation

---

**Full Changelog:** See [CHANGELOG.md](CHANGELOG.md) for detailed changes.
