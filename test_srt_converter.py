"""
Test USFM to SRT converter
"""
from pathlib import Path
from usfm_to_srt import convert_to_srt, convert_batch, find_timing_files
import glob

def test_single_conversion():
    """Test single chapter conversion"""
    
    print("="*60)
    print("  Test 1: Single Chapter Conversion")
    print("="*60)
    
    # Check for required files
    usfm_file = Path('42MRKsnd.SFM')
    timing_file = Path('C01-01-MRK-01-timing.txt')
    
    if not usfm_file.exists():
        print(f"\n[-] Test file not found: {usfm_file}")
        return False
    
    if not timing_file.exists():
        print(f"\n[-] Test file not found: {timing_file}")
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


def test_batch_processing():
    """Test batch processing with multiple timing files"""
    
    print("\n" + "="*60)
    print("  Test 2: Batch Processing (Mark only)")
    print("="*60)
    
    usfm_file = Path('42MRKsnd.SFM')
    
    if not usfm_file.exists():
        print(f"\n[-] USFM file not found: {usfm_file}")
        return False
    
    # Find Mark timing files
    timing_pattern = "mrk-timings/C*-MRK-*-timing.txt"
    timing_files = find_timing_files(timing_pattern)
    
    if not timing_files:
        print(f"\n[-] No timing files found matching: {timing_pattern}")
        print("    (Skipping batch test)")
        return True  # Don't fail if timing folder doesn't exist
    
    print(f"\nFound {len(timing_files)} Mark timing files")
    
    # Test batch processing
    output_folder = Path("test_batch_output")
    success = convert_batch(usfm_file, timing_files[:3], output_folder)  # Test with first 3 chapters
    
    if success and output_folder.exists():
        srt_files = list(output_folder.glob("*.srt"))
        print(f"\n[+] Generated {len(srt_files)} SRT files")
        
        # Cleanup
        import shutil
        shutil.rmtree(output_folder)
    
    return success


def test_combined_mode():
    """Test combined SRT generation"""
    
    print("\n" + "="*60)
    print("  Test 3: Combined Mode")
    print("="*60)
    
    usfm_file = Path('42MRKsnd.SFM')
    
    if not usfm_file.exists():
        print(f"\n[-] USFM file not found: {usfm_file}")
        return False
    
    # Find Mark timing files  
    timing_pattern = "mrk-timings/C*-MRK-*-timing.txt"
    timing_files = find_timing_files(timing_pattern)
    
    if not timing_files:
        print(f"\n[-] No timing files found matching: {timing_pattern}")
        print("    (Skipping combined test)")
        return True
    
    # Test combined mode with first 3 chapters
    output_folder = Path("test_combined_output")
    success = convert_batch(usfm_file, timing_files[:3], output_folder, combined=True)
    
    if success and output_folder.exists():
        combined_file = output_folder / f"{usfm_file.stem}_complete.srt"
        if combined_file.exists():
            size = combined_file.stat().st_size
            print(f"\n[+] Combined SRT created: {size:,} bytes")
        
        # Cleanup
        import shutil
        shutil.rmtree(output_folder)
    
    return success


if __name__ == "__main__":
    results = []
    
    # Run tests
    results.append(("Single Conversion", test_single_conversion()))
    results.append(("Batch Processing", test_batch_processing()))
    results.append(("Combined Mode", test_combined_mode()))
    
    # Summary
    print("\n" + "="*60)
    print("  Test Summary")
    print("="*60)
    
    for test_name, passed in results:
        status = "[+]" if passed else "[-]"
        print(f"{status} {test_name}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n[*] All tests passed!")
    else:
        print("\n[-] Some tests failed!")
