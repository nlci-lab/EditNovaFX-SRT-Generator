# Changelog

All notable changes to the USFM to SRT Converter will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1-alpha] - 2026-03-09

### Added - Batch Processing Support
- **Batch Mode:** Process entire books with multiple timing files at once
- **Folder Input:** Pass a folder containing timing files instead of individual files
- **Combined Output:** `--combined` flag to merge all chapters into single SRT file
- **Smart Detection:** Automatically detects single vs batch mode based on input
- **Chapter Sorting:** Automatically sorts timing files by chapter number
- **Empty Chapter Warnings:** Alerts when timing files don't match USFM content
- **Comprehensive Tests:** Added test suite for single, batch, and combined modes

### Changed
- **CLI Interface:** Enhanced to support both single and batch modes
- **Version System:** Updated to v0.1.1-alpha with version in EXE filename
- **Help Text:** Updated usage examples to show batch processing options
- **Windows Compatibility:** Replaced Unicode emojis with ASCII symbols ([+], [-], [!], [*])
- **Build System:** Version extraction from Python file for automated builds

### Technical Details
- Batch processing maintains backward compatibility with single file mode
- Combined mode creates sequential subtitle numbering across all chapters
- Output files named as `{book}_ch{N}.srt` for separate mode
- Output file named as `{book}_complete.srt` for combined mode
- Timing files automatically sorted by chapter using regex pattern

### Example Usage
```bash
# Single chapter (backward compatible)
usfm-to-srt.exe 42MRK.SFM C01-01-MRK-01-timing.txt

# Batch processing - separate files
usfm-to-srt.exe 42MRK.SFM ./timing_files/ ./output/

# Batch processing - combined file
usfm-to-srt.exe 42MRK.SFM ./timing_files/ ./output/ --combined
```

---

## [0.1.0-alpha] - 2026-03-09

### ⚠️ Alpha Release Warning
**This is an alpha release for testing purposes only. Use at your own risk.**
- Not recommended for production use
- May contain bugs or incomplete features
- API and behavior may change in future releases

### Added
- **Core Functionality**
  - USFM parser with chapter-specific filtering
  - Timing file parser supporting segment IDs (1a, 1b, etc.)
  - Text segmentation by punctuation marks (. ? ! : ; ,)
  - SRT subtitle generation with proper timestamp formatting
  - Support for section headings (\s, \s1, \s2 markers)
  
- **Text Processing**
  - Removal of footnotes (\f...\f*)
  - Removal of cross-references (\x...\x*)
  - Cleaning of USFM formatting markers
  - UTF-8 encoding support for multilingual content
  
- **Build System**
  - PyInstaller-based EXE build process
  - Automated build script (build.bat)
  - Standalone Windows executable (~8-12 MB)
  - No Python runtime required for EXE deployment
  
- **Documentation**
  - Comprehensive README with usage examples
  - C# integration guide for video generation workflows
  - Test suite with sample files (Mark chapter 1)
  - Command-line interface documentation
  
- **Project Files**
  - Git repository with .gitignore
  - Requirements file (pyinstaller for builds)
  - Test script with validation

### Technical Details
- **Language:** Pure Python (stdlib only - no runtime dependencies)
- **Python Version:** 3.7+
- **Platform:** Windows (EXE), cross-platform (Python script)
- **Input Formats:** USFM 3.x, tab-delimited timing files
- **Output Format:** SRT (SubRip subtitle format)

### Known Limitations
- Single chapter processing (one timing file = one chapter)
- Verse segmentation based on punctuation only
- Section headings create separate subtitle entries
- No optimization for long verses (no auto-split)

### Testing
Tested with:
- 42MRKsnd.SFM (Mark in Sindhi)
- C01-01-MRK-01-timing.txt (Mark chapter 1)
- Generated 120 subtitles from 45 verses
- UTF-8 characters preserved correctly

### For Developers
- Exit codes: 0 (success), 1 (error)
- Command syntax: `usfm-to-srt <usfm_file> <timing_file> [output_file]`
- C# integration examples provided
- Suitable for video generation pipelines (USFM + audio + timing → video)

---

## Roadmap for Future Releases

### Potential Features (Not Yet Implemented)
- Batch processing (multiple chapters)
- Automatic verse segmentation optimization
- Configuration file support
- Alternative timing file formats
- Subtitle styling options
- Multi-chapter USFM auto-detection
- Progress reporting/verbose mode
- GUI interface

### How to Report Issues
This is an alpha release. Please test thoroughly and report:
- Conversion errors or failures
- Character encoding issues
- Timing synchronization problems
- Documentation gaps or unclear instructions

---

**Version:** v0.1.0-alpha  
**Release Date:** March 9, 2026  
**Status:** Alpha - Testing Only
