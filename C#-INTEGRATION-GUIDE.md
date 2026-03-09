# C# Integration Guide for USFM to SRT Converter

## Overview
This guide explains how to integrate the USFM to SRT converter into your C# video generation application.

## Deployment Options

### Option 1: Use Standalone EXE (Recommended)
- **File:** `usfm-to-srt.exe`
- **Size:** ~8-12 MB
- **Advantages:**
  - No Python installation required on user machines
  - Single file deployment
  - Faster startup
  - No version conflicts

### Option 2: Use Python Script
- **File:** `usfm_to_srt.py`
- **Requirements:** Python 3.7+ installed
- **Advantages:**
  - Easier to modify/debug
  - Smaller file size
  - Can see Python source code

**Recommendation:** Use the EXE for production deployment.

## Exit Codes

The converter returns specific exit codes:

| Exit Code | Meaning | Action |
|-----------|---------|--------|
| **0** | Success | SRT file generated successfully |
| **1** | Error | File not found, I/O error, invalid format |

## C# Integration Examples

### Example 1: Basic Integration with EXE

```csharp
using System;
using System.Diagnostics;
using System.IO;

public class UsfmToSrtConverter
{
    private readonly string converterPath;
    
    public UsfmToSrtConverter(string exePath)
    {
        // Path to usfm-to-srt.exe
        converterPath = exePath;
    }
    
    public ConversionResult Convert(string usfmFile, string timingFile, string outputFile = null)
    {
        var startInfo = new ProcessStartInfo
        {
            FileName = converterPath,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        
        // Build arguments
        if (string.IsNullOrEmpty(outputFile))
        {
            startInfo.Arguments = $"\"{usfmFile}\" \"{timingFile}\"";
        }
        else
        {
            startInfo.Arguments = $"\"{usfmFile}\" \"{timingFile}\" \"{outputFile}\"";
        }
        
        using (var process = Process.Start(startInfo))
        {
            string output = process.StandardOutput.ReadToEnd();
            string errors = process.StandardError.ReadToEnd();
            
            process.WaitForExit();
            
            return new ConversionResult
            {
                ExitCode = process.ExitCode,
                Output = output,
                Errors = errors,
                Success = process.ExitCode == 0
            };
        }
    }
}

public class ConversionResult
{
    public int ExitCode { get; set; }
    public string Output { get; set; }
    public string Errors { get; set; }
    public bool Success { get; set; }
    
    public string GetStatusMessage()
    {
        return ExitCode == 0 
            ? "✓ SRT file generated successfully" 
            : "✗ Conversion failed - check error details";
    }
}
    
    private UserChoice ShowValidationErrorDialog(string errorDetails)
    {
        // Show a dialog with three options:
        // 1. "Clean up USFM file first" (recommended)
        // 2. "Convert anyway (may lose data)"
        // 3. "Cancel"
        
        // Example with MessageBox:
        var dialogResult = MessageBox.Show(
            "The USFM file contains validation errors and cannot be converted cleanly.\n\n" +
            "Details:\n" + errorDetails + "\n\n" +
            "Options:\n" +
            "• YES: Convert anyway (may lose data)\n" +
            "• NO: Cancel and clean up USFM file first (recommended)\n",
            "USFM Validation Error",
            MessageBoxButtons.YesNo,
            MessageBoxIcon.Warning,
            MessageBoxDefaultButton.Button2
        );
        
        return dialogResult == DialogResult.Yes 
            ? UserChoice.ConvertAnyway 
            : UserChoice.CleanupFirst;
    }
}

public class ConversionResult
{
    public int ExitCode { get; set; }
    public string Output { get; set; }
    public string Errors { get; set; }
    public bool Success { get; set; }
    public bool UserCancelled { get; set; }
    
    public string GetStatusMessage()
    {
        switch (ExitCode)
        {
            case 0:
                return "✓ Conversion successful";
            case 1:
                return "✗ Conversion failed - check error details";
            case 2:
                return "⚠ USFM validation error - file needs cleanup";
            default:
                return "✗ Unknown error";
        }
    }
}

public enum UserChoice
{
    CleanupFirst,
    ConvertAnyway,
    Cancel
}
```

## Usage Examples

### Example 1: Basic Video Generation Workflow

```csharp
// Initialize converter (pointing to the EXE)
var converter = new UsfmToSrtConverter(@".\dist\usfm-to-srt.exe");

// Convert USFM + timing to SRT
var result = converter.Convert(
    usfmFile: @"C:\BibleFiles\42MRK.SFM",
    timingFile: @"C:\BibleFiles\C01-01-MRK-01-timing.txt",
    outputFile: @"C:\Output\mark-chapter1.srt"
);

if (result.Success)
{
    Console.WriteLine("SRT generated successfully!");
    Console.WriteLine($"Output: {result.Output}");
    
    // Now generate video with MP3 + SRT
    GenerateVideo(
        audioFile: @"C:\Audio\mark-chapter1.mp3",
        subtitleFile: @"C:\Output\mark-chapter1.srt",
        outputVideo: @"C:\Videos\mark-chapter1.mp4"
    );
}
else
{
    Console.WriteLine($"Error: {result.Errors}");
}
```

### Example 2: Batch Chapter Processing (Built-in)

**New in v3.0:** The converter now supports batch processing natively!

```csharp
/// <summary>
/// Process entire book using converter's built-in batch processing
/// </summary>
public ConversionResult ProcessEntireBook(
    string usfmFile,
    string timingFolder,
    string outputFolder,
    bool combined = false)
{
    var converter = new UsfmToSrtConverter(@".\dist\usfm-to-srt.exe");
    
    Directory.CreateDirectory(outputFolder);
    
    var startInfo = new ProcessStartInfo
    {
        FileName = converter.ConverterPath,
        RedirectStandardOutput = true,
        RedirectStandardError = true,
        UseShellExecute = false,
        CreateNoWindow = true
    };
    
    // Build arguments for batch mode
    var args = $"\"{usfmFile}\" \"{timingFolder}\" \"{outputFolder}\"";
    if (combined)
    {
        args += " --combined";
    }
    
    startInfo.Arguments = args;
    
    using (var process = Process.Start(startInfo))
    {
        string output = process.StandardOutput.ReadToEnd();
        string errors = process.StandardError.ReadToEnd();
        
        process.WaitForExit();
        
        return new ConversionResult
        {
            ExitCode = process.ExitCode,
            Output = output,
            Errors = errors,
            Success = process.ExitCode == 0
        };
    }
}
```

**Usage:**
```csharp
// Process all chapters as separate SRT files
var result = ProcessEntireBook(
    usfmFile: @"C:\Bible\42MRK.SFM",
    timingFolder: @"C:\Timing\Mark\",
    outputFolder: @"C:\Output\Subtitles\"
);

// OR: Generate one combined SRT for entire book
var result = ProcessEntireBook(
    usfmFile: @"C:\Bible\42MRK.SFM",
    timingFolder: @"C:\Timing\Mark\",
    outputFolder: @"C:\Output\Subtitles\",
    combined: true  // Creates 42MRK_complete.srt
);
```

### Example 3: Manual Batch Processing (C# Loop)

If you need more control (progress reporting, custom filenames), you can still loop manually:

```csharp
public async Task<BatchResult> ProcessMultipleChapters(
    string usfmFile,
    List<string> timingFiles,
    string outputFolder)
{
    var converter = new UsfmToSrtConverter(@".\dist\usfm-to-srt.exe");
    var results = new BatchResult();
    
    Directory.CreateDirectory(outputFolder);
    
    foreach (var timingFile in timingFiles)
    {
        // Extract chapter number from timing filename
        var chapterNum = ExtractChapterNumber(timingFile);
        var outputFile = Path.Combine(outputFolder, $"chapter-{chapterNum}.srt");
        
        var result = await Task.Run(() => 
            converter.Convert(usfmFile, timingFile, outputFile));
        
        if (result.Success)
        {
            results.SuccessCount++;
            results.GeneratedFiles.Add(outputFile);
        }
        else
        {
            results.ErrorCount++;
            results.FailedFiles.Add(new FailedFile
            {
                Path = timingFile,
                Reason = result.Errors
            });
        }
    }
    
    return results;
}
```

### Example 4: Full Video Pipeline Integration

```csharp
public class VideoGenerator
{
    private readonly UsfmToSrtConverter srtConverter;
    
    public VideoGenerator(string converterPath)
    {
        srtConverter = new UsfmToSrtConverter(converterPath);
    }
    
    public VideoResult GenerateChapterVideo(
        string usfmFile,
        string timingFile,
        string audioFile,
        string outputVideo)
    {
        // Step 1: Generate SRT from USFM
        var tempSrt = Path.GetTempFileName() + ".srt";
        
        var srtResult = srtConverter.Convert(usfmFile, timingFile, tempSrt);
        
        if (!srtResult.Success)
        {
            return new VideoResult 
            { 
                Success = false, 
                Error = "Failed to generate SRT: " + srtResult.Errors 
            };
        }
        
        // Step 2: Combine audio + subtitles into video using FFmpeg
        var ffmpegResult = RunFFmpeg(
            audioFile: audioFile,
            subtitleFile: tempSrt,
            outputFile: outputVideo
        );
        
        // Cleanup
        File.Delete(tempSrt);
        
        return ffmpegResult;
    }
    
    private VideoResult RunFFmpeg(string audioFile, string subtitleFile, string outputFile)
    {
        // Example FFmpeg command to create video from audio + SRT
        var ffmpegArgs = $"-i \"{audioFile}\" " +
                        $"-vf \"subtitles='{subtitleFile}':force_style='FontSize=24'\" " +
                        $"-c:a copy \"{outputFile}\"";
        
        var startInfo = new ProcessStartInfo
        {
            FileName = "ffmpeg.exe",
            Arguments = ffmpegArgs,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        
        using (var process = Process.Start(startInfo))
        {
            process.WaitForExit();
            
            return new VideoResult
            {
                Success = process.ExitCode == 0,
                OutputFile = outputFile
            };
        }
    }
}
```

### Example 4: Using Python Script Instead of EXE

```csharp
public class UsfmToSrtConverterPython
{
    private readonly string pythonPath;
    private readonly string scriptPath;
    
    public UsfmToSrtConverterPython(string pythonExe, string scriptFile)
    {
        pythonPath = pythonExe;  // e.g., "python.exe" or "C:\\Python39\\python.exe"
        scriptPath = scriptFile;  // e.g., "usfm_to_srt.py"
    }
    
    public ConversionResult Convert(string usfmFile, string timingFile, string outputFile = null)
    {
        var startInfo = new ProcessStartInfo
        {
            FileName = pythonPath,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        
        // Build arguments: python usfm_to_srt.py <args>
        if (string.IsNullOrEmpty(outputFile))
        {
            startInfo.Arguments = $"\"{scriptPath}\" \"{usfmFile}\" \"{timingFile}\"";
        }
        else
        {
            startInfo.Arguments = $"\"{scriptPath}\" \"{usfmFile}\" \"{timingFile}\" \"{outputFile}\"";
        }
        
        using (var process = Process.Start(startInfo))
        {
            string output = process.StandardOutput.ReadToEnd();
            string errors = process.StandardError.ReadToEnd();
            
            process.WaitForExit();
            
            return new ConversionResult
            {
                ExitCode = process.ExitCode,
                Output = output,
                Errors = errors,
                Success = process.ExitCode == 0
            };
        }
    }
}

## Supporting Classes

```csharp
public class BatchResult
{
    public int SuccessCount { get; set; }
    public int ErrorCount { get; set; }
    public List<string> GeneratedFiles { get; set; } = new List<string>();
    public List<FailedFile> FailedFiles { get; set; } = new List<FailedFile>();
    
    public bool AllSucceeded => ErrorCount == 0;
    public string Summary => $"{SuccessCount} succeeded, {ErrorCount} failed";
}

public class FailedFile
{
    public string Path { get; set; }
    public string Reason { get; set; }
}

public class VideoResult
{
    public bool Success { get; set; }
    public string OutputFile { get; set; }
    public string Error { get; set; }
}
```

## Command Line Usage

### Basic Conversion
```bash
usfm-to-srt.exe "C:\Books\42MRK.SFM" "C:\Timing\C01-01-MRK-01-timing.txt"
```

### With Custom Output Path
```bash
usfm-to-srt.exe "C:\Books\42MRK.SFM" "C:\Timing\C01-01-MRK-01-timing.txt" "C:\Output\mark-ch1.srt"
```

### Output Naming Convention
If you don't specify output file, the converter generates:
- Input: `42MRK.SFM` → Output: `42MRK.srt`
- Input: `01GEN.SFM` → Output: `01GEN.srt`

## Best Practices

### 1. Validate Input Files Before Conversion
Check that files exist before calling the converter:

```csharp
public bool ValidateInputs(string usfmFile, string timingFile, out string error)
{
    if (!File.Exists(usfmFile))
    {
        error = $"USFM file not found: {usfmFile}";
        return false;
    }
    
    if (!File.Exists(timingFile))
    {
        error = $"Timing file not found: {timingFile}";
        return false;
    }
    
    error = null;
    return true;
}
```

### 2. Use Temporary Files for Intermediate SRT Files
If generating video, create SRT in temp directory:

```csharp
var tempSrt = Path.Combine(Path.GetTempPath(), $"{Guid.NewGuid()}.srt");
try
{
    // Convert to SRT
    var result = converter.Convert(usfmFile, timingFile, tempSrt);
    
    if (result.Success)
    {
        // Use SRT for video generation
        GenerateVideo(audioFile, tempSrt, outputVideo);
    }
}
finally
{
    // Cleanup
    if (File.Exists(tempSrt))
        File.Delete(tempSrt);
}
```

### 3. Capture and Log Converter Output
Always capture stdout and stderr for debugging:

```csharp
public ConversionResult ConvertWithLogging(string usfmFile, string timingFile, string outputFile)
{
    var result = converter.Convert(usfmFile, timingFile, outputFile);
    
    // Log to file or application log
    logger.LogInformation($"USFM to SRT conversion: {(result.Success ? "SUCCESS" : "FAILED")}");
    logger.LogInformation($"USFM: {usfmFile}");
    logger.LogInformation($"Timing: {timingFile}");
    logger.LogInformation($"Output: {outputFile}");
    
    if (!string.IsNullOrEmpty(result.Output))
        logger.LogInformation($"Converter output: {result.Output}");
    
    if (!result.Success && !string.IsNullOrEmpty(result.Errors))
        logger.LogError($"Converter errors: {result.Errors}");
    
    return result;
}
```

### 4. Parse Output for Progress Information
The converter outputs progress information that you can display to users:

```csharp
public string ParseConversionStats(string output)
{
    // Look for error patterns like:
    // "At Point(row=272, column=180):"
    
    var match = Regex.Match(output, 
        @"At Point\(row=(\d+), column=(\d+)\):(.+)");
    // Example output: "Parsed 45 verses, 121 timing entries, generated 120 subtitles"
    var match = Regex.Match(output, @"generated (\d+) subtitles");
    
    if (match.Success)
    {
        return $"Successfully generated {match.Groups[1].Value} subtitles";
    }
    
    return "Conversion completed";
}
```

### 5. Provide Clear User Interface

**Recommended UI Flow for Video Generation:**

1. User selects USFM file, timing file, and audio file
2. Show progress: "Generating subtitles..."
3. Call converter to create SRT
4. If successful:
   - Show progress: "Creating video..."
   - Generate video with FFmpeg
   - Show success: "Video created successfully!"
   - Offer to open video file
5. If failed:
   - Show error dialog with details from stderr
   - Offer to view log file

```csharp
public async Task<bool> GenerateVideoWithUI(
    string usfmFile, 
    string timingFile, 
    string audioFile,
    string outputVideo,
    IProgress<string> progress)
{
    progress?.Report("Generating subtitles from USFM...");
    
    var tempSrt = Path.GetTempFileName() + ".srt";
    var converter = new UsfmToSrtConverter(@".\dist\usfm-to-srt.exe");
    
    var result = await Task.Run(() => 
        converter.Convert(usfmFile, timingFile, tempSrt));
    
    if (!result.Success)
    {
        MessageBox.Show(
            $"Failed to generate subtitles:\n\n{result.Errors}",
            "Error",
            MessageBoxButtons.OK,
            MessageBoxIcon.Error);
        return false;
    }
    
    progress?.Report("Creating video with subtitles...");
    
    // Generate video (FFmpeg or other tool)
    var videoResult = await GenerateVideoAsync(audioFile, tempSrt, outputVideo);
    
    File.Delete(tempSrt); // Cleanup
    
    if (videoResult)
    {
        progress?.Report("Video created successfully!");
        
        var open = MessageBox.Show(
            $"Video saved to:\n{outputVideo}\n\nOpen now?",
            "Success",
            MessageBoxButtons.YesNo,
            MessageBoxIcon.Information);
        
        if (open == DialogResult.Yes)
        {
            Process.Start(new ProcessStartInfo(outputVideo) { UseShellExecute = true });
        }
        
        return true;
    }
    
    return false;
}
```

## Testing Checklist

- [ ] Test with valid USFM + timing file → expect exit code 0, SRT generated
- [ ] Test with missing USFM file → expect exit code 1, error message
- [ ] Test with missing timing file → expect exit code 1, error message
- [ ] Test with mismatched files (different chapters) → expect partial or no output
- [ ] Test with USFM containing special characters (Devanagari, Arabic, etc.) → verify UTF-8 preserved
- [ ] Test with multiple chapters in USFM → verify only target chapter extracted
- [ ] Test SRT output in video player (VLC, Media Player) → verify timing and text display
- [ ] Test on machine without Python installed → verify EXE runs standalone
- [ ] Test full video pipeline → USFM + timing + audio → video with subtitles

## Troubleshooting

### "File not found" error
- Ensure the path to `usfm-to-srt.exe` is correct
- Use absolute paths or ensure working directory is set correctly
- Verify the EXE was built successfully (check `dist\` folder)

### Exit code always 1
- Check if input files exist (USFM and timing file)
- Verify files have read permissions
- Check StandardError output for specific error message
- Ensure timing file format matches expected structure (tab-delimited with chapter info)

### SRT file generated but empty
- Check if chapter in timing file matches chapter in USFM
- Verify timing file has `\separators` header
- Ensure verse numbers in timing file exist in USFM chapter

### Unicode/special characters not showing correctly
- SRT files use UTF-8 encoding
- Test with media players that support UTF-8 (VLC, Windows Media Player)
- Verify video encoding settings preserve UTF-8

### Video generation fails
- Check FFmpeg installation and path
- Verify SRT file is valid (open in text editor)
- Test SRT separately from audio in video player
- Check FFmpeg error output for codec issues

## Support

For issues with the converter:
1. Check error messages in StandardError
2. Verify exit code (0 = success, 1 = error)
3. Review output messages in StandardOutput
4. Test converter directly from command line to isolate C# integration issues

        }
        
        return true;
    }
    
    return false;
}
```

## Testing Checklist

- [ ] Test with valid USFM + timing file → expect exit code 0, SRT generated
- [ ] Test with missing USFM file → expect exit code 1, error message
- [ ] Test with missing timing file → expect exit code 1, error message
- [ ] Test with mismatched files (different chapters) → expect partial or no output
- [ ] Test with USFM containing special characters (Devanagari, Arabic, etc.) → verify UTF-8 preserved
- [ ] Test with multiple chapters in USFM → verify only target chapter extracted
- [ ] Test SRT output in video player (VLC, Media Player) → verify timing and text display
- [ ] Test on machine without Python installed → verify EXE runs standalone
- [ ] Test full video pipeline → USFM + timing + audio → video with subtitles

## Troubleshooting

### "File not found" error
- Ensure the path to `usfm-to-srt.exe` is correct
- Use absolute paths or ensure working directory is set correctly
- Verify the EXE was built successfully (check `dist\` folder)

### Exit code always 1
- Check if input files exist (USFM and timing file)
- Verify files have read permissions
- Check StandardError output for specific error message
- Ensure timing file format matches expected structure (tab-delimited with chapter info)

### SRT file generated but empty
- Check if chapter in timing file matches chapter in USFM
- Verify timing file has `\separators` header
- Ensure verse numbers in timing file exist in USFM chapter

### Unicode/special characters not showing correctly
- SRT files use UTF-8 encoding
- Test with media players that support UTF-8 (VLC, Windows Media Player)
- Verify video encoding settings preserve UTF-8

### Video generation fails
- Check FFmpeg installation and path
- Verify SRT file is valid (open in text editor)
- Test SRT separately from audio in video player
- Check FFmpeg error output for codec issues

## Support

For issues with the converter:
1. Check error messages in StandardError
2. Verify exit code (0 = success, 1 = error)
3. Review output messages in StandardOutput
4. Test converter directly from command line to isolate C# integration issues
