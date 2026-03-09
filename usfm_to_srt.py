"""
USFM to SRT Converter
Converts USFM Bible files + timing files to SRT subtitle format
"""
import sys
import re
from pathlib import Path
from datetime import timedelta


class USFMParser:
    """Parse USFM files and extract verse text"""
    
    def __init__(self, usfm_content, target_chapter=None):
        self.content = usfm_content
        self.target_chapter = target_chapter  # Only parse this chapter
        self.verses = {}  # verse_num -> full_text
        self.sections = {}  # section_marker (s1, s2, etc.) -> heading_text
        self.chapter = None
        self._parse()
    
    def _clean_text(self, text):
        """Remove USFM markers and notes from text"""
        # Remove footnotes \f + ... \f* (everything between including nested markers)
        text = re.sub(r'\\f\s*\+[^\\]*(?:\\[^\\]+)*?\\f\*', '', text)
        
        # Remove cross-references \x + ... \x* (everything between including nested markers)
        text = re.sub(r'\\x\s*\+[^\\]*(?:\\[^\\]+)*?\\x\*', '', text)
        
        # Remove character formatting markers like \bk ... \bk*, \wj ... \wj*, etc.
        text = re.sub(r'\\(?:bk|wj|nd|tl|qs)\s*([^\\]*?)\\(?:bk|wj|nd|tl|qs)\*', r'\1', text)
        
        # Remove all remaining USFM markers (but keep the text after them)
        # This handles \q1, \q2, \p, \m, \v, \fr, \xo, \xt, etc.
        text = re.sub(r'\\[a-z0-9]+\*?', ' ', text)
        
        # Clean up extra spaces and special characters left behind
        text = re.sub(r'\s*\+\s*', ' ', text)  # Remove standalone +
        text = re.sub(r'\s*\*\s*', ' ', text)  # Remove standalone *
        text = re.sub(r'\s+', ' ', text)       # Normalize whitespace
        text = text.strip()
        
        return text
    
    def _parse(self):
        """Parse USFM content and extract verses and sections"""
        lines = self.content.split('\n')
        
        current_verse = None
        current_verse_text = []
        section_counter = 0
        in_target_chapter = False  # Track if we're in the target chapter
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract chapter number
            if line.startswith('\\c '):
                self.chapter = line[3:].strip()
                
                # Check if this is our target chapter
                if self.target_chapter:
                    in_target_chapter = (self.chapter == str(self.target_chapter))
                    
                    # If we've passed our target chapter, stop parsing
                    if self.chapter and int(self.chapter) > int(self.target_chapter):
                        break
                else:
                    in_target_chapter = True  # Parse all chapters if no target specified
                
                # Reset counters when entering new chapter
                if in_target_chapter:
                    section_counter = 0
                
                continue
            
            # Only process if we're in the target chapter (or no target specified)
            if not in_target_chapter:
                continue
            
            # Extract section headings
            if line.startswith('\\s'):
                section_counter += 1
                # Get the heading text (everything after \s, \s1, \s2, etc.)
                heading = re.sub(r'^\\s\d*\s*', '', line)
                heading = self._clean_text(heading)
                if heading:
                    self.sections[f's{section_counter}'] = heading
                continue
            
            # Skip intro materials and headers
            if line.startswith(('\\id', '\\h', '\\toc', '\\mt', '\\imt', '\\im', 
                               '\\is', '\\io', '\\iot', '\\r', '\\ip')):
                continue
            
            # Extract verse number and text
            verse_match = re.match(r'^\\v\s+(\d+(?:-\d+)?)\s+(.*)$', line)
            if verse_match:
                # Save previous verse if exists
                if current_verse is not None and current_verse_text:
                    full_text = ' '.join(current_verse_text)
                    self.verses[current_verse] = self._clean_text(full_text)
                
                # Start new verse
                current_verse = verse_match.group(1)
                current_verse_text = [verse_match.group(2)]
                continue
            
            # Continuation of current verse (poetry, paragraphs, etc.)
            if current_verse is not None and line.startswith('\\'):
                # This is a continuation line (like \q1, \q2, \p, \m)
                text = line
                current_verse_text.append(text)
        
        # Save last verse
        if current_verse is not None and current_verse_text:
            full_text = ' '.join(current_verse_text)
            self.verses[current_verse] = self._clean_text(full_text)
    
    def get_verse_text(self, verse_num):
        """Get text for a specific verse number"""
        return self.verses.get(str(verse_num), '')
    
    def get_section_heading(self, section_marker):
        """Get section heading text (e.g., 's1', 's2')"""
        return self.sections.get(section_marker, '')


class TimingParser:
    """Parse timing files"""
    
    def __init__(self, timing_content):
        self.entries = []
        self.level = None
        self.separators = []
        self.chapter = None
        self._parse(timing_content)
    
    def _parse(self, content):
        """Parse timing file"""
        lines = content.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract chapter from timing file
            if line.startswith('\\c'):
                self.chapter = line.split()[1] if len(line.split()) > 1 else None
                continue
            
            # Skip other USFM markers
            if line.startswith('\\id'):
                continue
            
            # Extract level
            if line.startswith('\\level'):
                self.level = line.split()[1] if len(line.split()) > 1 else None
                continue
            
            # Extract separators
            if line.startswith('\\separators'):
                # Get everything after \separators
                sep_text = line[12:].strip()
                # Split by spaces to get individual separators
                self.separators = sep_text.split()
                continue
            
            # Parse timing entries: start_time end_time segment_id
            parts = line.split('\t')
            if len(parts) >= 3:
                try:
                    start_time = float(parts[0])
                    end_time = float(parts[1])
                    segment_id = parts[2]
                    
                    self.entries.append({
                        'start': start_time,
                        'end': end_time,
                        'segment': segment_id
                    })
                except ValueError:
                    # Skip lines that don't have valid numbers
                    continue


class TextSegmenter:
    """Split verse text into segments based on separators"""
    
    def __init__(self, separators):
        self.separators = separators
    
    def segment_text(self, text, num_segments):
        """
        Split text into specified number of segments using separators
        Returns list of text segments
        """
        if num_segments == 1:
            return [text]
        
        # Create regex pattern from separators
        # Escape special regex characters
        escaped_seps = [re.escape(sep) for sep in self.separators]
        pattern = f"([{''.join(escaped_seps)}])"
        
        # Split text but keep separators
        parts = re.split(pattern, text)
        
        # Reconstruct segments with separators attached
        segments = []
        current = ''
        
        for part in parts:
            if not part:
                continue
            
            current += part
            
            # If this part is a separator, we complete a segment
            if part in self.separators:
                segments.append(current.strip())
                current = ''
        
        # Add any remaining text
        if current.strip():
            segments.append(current.strip())
        
        # If we have more segments than needed, merge the extras
        if len(segments) > num_segments:
            # Keep first (num_segments - 1) segments as-is
            # Merge remaining into last segment
            merged_last = ' '.join(segments[num_segments - 1:])
            segments = segments[:num_segments - 1] + [merged_last]
        
        # If we have fewer segments than needed, just return what we have
        # The matching will handle missing segments gracefully
        
        return segments


class SRTGenerator:
    """Generate SRT subtitle file"""
    
    def __init__(self, usfm_parser, timing_parser):
        self.usfm = usfm_parser
        self.timing = timing_parser
        self.segmenter = TextSegmenter(timing_parser.separators)
    
    def _format_timestamp(self, seconds):
        """Convert seconds to SRT timestamp format: HH:MM:SS,mmm"""
        td = timedelta(seconds=seconds)
        total_seconds = int(td.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        secs = total_seconds % 60
        millis = int((seconds - total_seconds) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def _parse_segment_id(self, segment_id):
        """
        Parse segment ID like '2a', '15c', 's1', '9'
        Returns: (verse_num or section_marker, segment_letter or None)
        """
        # Check if it's a section marker (s1, s2, etc.)
        if segment_id.startswith('s'):
            return ('section', segment_id)
        
        # Parse verse number with optional segment letter
        match = re.match(r'^(\d+)([a-z])?$', segment_id)
        if match:
            verse_num = match.group(1)
            segment_letter = match.group(2)
            return (verse_num, segment_letter)
        
        return (None, None)
    
    def _get_text_for_segment(self, verse_num, segment_letter, verse_segments):
        """Get text for a specific segment"""
        if segment_letter is None:
            # Return full verse
            return self.usfm.get_verse_text(verse_num)
        
        # Get segment by letter (a=0, b=1, c=2, etc.)
        segment_index = ord(segment_letter) - ord('a')
        
        if segment_index < len(verse_segments):
            return verse_segments[segment_index]
        
        return ''
    
    def generate(self):
        """Generate SRT content"""
        srt_lines = []
        subtitle_counter = 1
        
        # First pass: identify verses that have segments
        verse_segments_map = {}  # verse_num -> list of timing entries
        
        for entry in self.timing.entries:
            verse_num, segment_letter = self._parse_segment_id(entry['segment'])
            
            if verse_num != 'section':
                if verse_num not in verse_segments_map:
                    verse_segments_map[verse_num] = []
                verse_segments_map[verse_num].append(entry)
        
        # Pre-split verses that have multiple segments
        verse_text_segments = {}  # verse_num -> list of text segments
        
        for verse_num, entries in verse_segments_map.items():
            verse_text = self.usfm.get_verse_text(verse_num)
            if not verse_text:
                continue
            
            # Check if this verse has segments (entries with letters)
            has_segments = any(
                self._parse_segment_id(e['segment'])[1] is not None 
                for e in entries
            )
            
            if has_segments and len(entries) > 1:
                # Split the verse text into segments
                segments = self.segmenter.segment_text(verse_text, len(entries))
                verse_text_segments[verse_num] = segments
            else:
                # No segments, keep full text
                verse_text_segments[verse_num] = [verse_text]
        
        # Second pass: generate SRT in original timing file order
        for entry in self.timing.entries:
            verse_num, segment_letter = self._parse_segment_id(entry['segment'])
            
            text = ''
            
            if verse_num == 'section':
                # Section heading
                section_marker = segment_letter
                text = self.usfm.get_section_heading(section_marker)
            else:
                # Regular verse
                if verse_num in verse_text_segments:
                    segments = verse_text_segments[verse_num]
                    
                    if segment_letter:
                        # Get specific segment by letter
                        segment_index = ord(segment_letter) - ord('a')
                        if segment_index < len(segments):
                            text = segments[segment_index]
                    else:
                        # No letter, use full text (first segment)
                        text = segments[0] if segments else ''
            
            # Add to SRT if we have text
            if text:
                srt_lines.append(str(subtitle_counter))
                srt_lines.append(
                    f"{self._format_timestamp(entry['start'])} --> "
                    f"{self._format_timestamp(entry['end'])}"
                )
                srt_lines.append(text)
                srt_lines.append('')  # Blank line between subtitles
                subtitle_counter += 1
        
        return '\n'.join(srt_lines)


def convert_to_srt(usfm_file, timing_file, output_file=None):
    """
    Convert USFM + timing file to SRT
    
    Args:
        usfm_file: Path to USFM file
        timing_file: Path to timing file
        output_file: Path to output SRT file (optional)
    """
    usfm_path = Path(usfm_file)
    timing_path = Path(timing_file)
    
    if not usfm_path.exists():
        print(f"✗ USFM file not found: {usfm_path}")
        return False
    
    if not timing_path.exists():
        print(f"✗ Timing file not found: {timing_path}")
        return False
    
    # Default output file
    if output_file is None:
        output_file = usfm_path.with_suffix('.srt')
    else:
        output_file = Path(output_file)
    
    print(f"\n📖 Processing:")
    print(f"   USFM:   {usfm_path.name}")
    print(f"   Timing: {timing_path.name}")
    
    try:
        # Read files
        usfm_content = usfm_path.read_text(encoding='utf-8')
        timing_content = timing_path.read_text(encoding='utf-8')
        
        # Parse timing file first to get chapter number
        timing_parser = TimingParser(timing_content)
        
        # Parse USFM with target chapter from timing file
        usfm_parser = USFMParser(usfm_content, target_chapter=timing_parser.chapter)
        
        print(f"   Verses: {len(usfm_parser.verses)}")
        print(f"   Timing entries: {len(timing_parser.entries)}")
        print(f"   Separators: {timing_parser.separators}")
        
        # Generate SRT
        generator = SRTGenerator(usfm_parser, timing_parser)
        srt_content = generator.generate()
        
        # Write output
        output_file.write_text(srt_content, encoding='utf-8')
        
        # Count subtitles
        subtitle_count = srt_content.count('\n\n')
        
        print(f"\n✓ Success!")
        print(f"   Output: {output_file}")
        print(f"   Subtitles: {subtitle_count}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point"""
    print("="*60)
    print("  USFM to SRT Converter v2.0")
    print("="*60)
    
    if len(sys.argv) < 3:
        print("""
Usage:
  python usfm_to_srt.py <usfm_file> <timing_file> [output_file]

Examples:
  python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt
  python usfm_to_srt.py 42MRKsnd.SFM C01-01-MRK-01-timing.txt output.srt

Input files:
  - USFM file: Bible text in USFM format
  - Timing file: Tab-separated timing data with \\separators header

Output:
  - SRT file: Standard subtitle format for video
        """)
        return
    
    usfm_file = sys.argv[1]
    timing_file = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else None
    
    success = convert_to_srt(usfm_file, timing_file, output_file)
    
    if success:
        print("\n✨ Done!")
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
