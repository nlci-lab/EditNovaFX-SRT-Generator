"""
Test USFM to SRT converter
"""
from pathlib import Path
from usfm_to_srt import convert_to_srt

def test_conversion():
    """Test the converter with sample files"""
    
    print("="*60)
    print("  Testing USFM to SRT Converter")
    print("="*60)
    
    # Check for required files
    usfm_file = Path('42MRKsnd.SFM')
    timing_file = Path('C01-01-MRK-01-timing.txt')
    
    if not usfm_file.exists():
        print(f"\n✗ Test file not found: {usfm_file}")
        return False
    
    if not timing_file.exists():
        print(f"\n✗ Test file not found: {timing_file}")
        return False
    
    # Run conversion
    success = convert_to_srt(usfm_file, timing_file)
    
    if success:
        # Show sample output
        output_file = usfm_file.with_suffix('.srt')
        if output_file.exists():
            print("\n" + "="*60)
            print("  Sample SRT Output (first 20 lines):")
            print("="*60)
            
            content = output_file.read_text(encoding='utf-8')
            lines = content.split('\n')[:20]
            
            for line in lines:
                print(line)
            
            if len(content.split('\n')) > 20:
                print("...")
                print(f"\n[{len(content.split('\n'))} total lines]")
    
    return success


if __name__ == "__main__":
    success = test_conversion()
    
    if success:
        print("\n✨ Test passed!")
    else:
        print("\n✗ Test failed!")
