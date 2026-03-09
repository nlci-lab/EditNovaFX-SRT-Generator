# C# Integration Guide for USFM Converter

## Overview
This guide explains how to integrate the USFM converter into your C# desktop application.

## Exit Codes

The `usfm-converter.exe` returns specific exit codes to help your application respond appropriately:

| Exit Code | Meaning | Action |
|-----------|---------|--------|
| **0** | Success | All files converted successfully |
| **1** | General Error | File not found, I/O error, etc. |
| **2** | Validation Error | USFM file has syntax errors - needs cleanup |

## C# Integration Example

### Basic Process Execution

```csharp
using System;
using System.Diagnostics;
using System.IO;

public class UsfmConverter
{
    private readonly string converterPath;
    
    public UsfmConverter(string exePath)
    {
        converterPath = exePath;
    }
    
    public ConversionResult ConvertFile(string inputPath, bool ignoreErrors = false)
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
        if (ignoreErrors)
        {
            startInfo.Arguments = $"--ignore-errors \"{inputPath}\"";
        }
        else
        {
            startInfo.Arguments = $"\"{inputPath}\"";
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
    
    public ConversionResult ConvertFileWithFeedback(string inputPath)
    {
        // First try without ignoring errors
        var result = ConvertFile(inputPath, ignoreErrors: false);
        
        if (result.ExitCode == 2)
        {
            // Validation error - ask user what to do
            var userChoice = ShowValidationErrorDialog(result.Output);
            
            switch (userChoice)
            {
                case UserChoice.CleanupFirst:
                    // Return error, let user fix the USFM file
                    return result;
                    
                case UserChoice.ConvertAnyway:
                    // Retry with ignore-errors flag
                    return ConvertFile(inputPath, ignoreErrors: true);
                    
                case UserChoice.Cancel:
                    // User cancelled
                    result.UserCancelled = true;
                    return result;
            }
        }
        
        return result;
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

### Example 1: Simple Conversion with Error Handling

```csharp
var converter = new UsfmConverter(@"C:\Path\To\usfm-converter.exe");
var result = converter.ConvertFile(@"C:\Books\42MRK.SFM");

if (result.Success)
{
    Console.WriteLine("Converted successfully!");
    Console.WriteLine($"Output: {result.Output}");
}
else if (result.ExitCode == 2)
{
    Console.WriteLine("USFM has validation errors.");
    Console.WriteLine("Please clean up the file and try again.");
    Console.WriteLine($"Details: {result.Output}");
}
else
{
    Console.WriteLine($"Error: {result.Errors}");
}
```

### Example 2: Interactive Conversion with User Choice

```csharp
var converter = new UsfmConverter(@".\dist\usfm-converter.exe");
var result = converter.ConvertFileWithFeedback(@"C:\Books\42MRK.SFM");

if (result.Success)
{
    ShowSuccessNotification("File converted successfully!");
}
else if (result.UserCancelled)
{
    // User chose to cancel - do nothing
}
else
{
    ShowErrorNotification(result.GetStatusMessage());
}
```

### Example 3: Batch Conversion with Progress

```csharp
public async Task<BatchConversionResult> ConvertMultipleFiles(
    IEnumerable<string> files, 
    IProgress<ConversionProgress> progress)
{
    var converter = new UsfmConverter(@".\dist\usfm-converter.exe");
    var results = new BatchConversionResult();
    var totalFiles = files.Count();
    var current = 0;
    
    foreach (var file in files)
    {
        current++;
        progress?.Report(new ConversionProgress 
        { 
            Current = current,
            Total = totalFiles,
            FileName = Path.GetFileName(file)
        });
        
        var result = await Task.Run(() => 
            converter.ConvertFileWithFeedback(file));
        
        if (result.Success)
        {
            results.SuccessCount++;
        }
        else if (result.ExitCode == 2)
        {
            results.ValidationErrorCount++;
            results.FailedFiles.Add(new FailedFile
            {
                Path = file,
                Reason = "USFM validation error",
                Details = result.Output
            });
        }
        else
        {
            results.ErrorCount++;
            results.FailedFiles.Add(new FailedFile
            {
                Path = file,
                Reason = "Conversion error",
                Details = result.Errors
            });
        }
    }
    
    return results;
}
```

## Command Line Options

### Standard Conversion
```
usfm-converter.exe "C:\Books\42MRK.SFM"
```

### Conversion with Error Ignoring
```
usfm-converter.exe --ignore-errors "C:\Books\42MRK.SFM"
```

### Batch Conversion (Folder)
```
usfm-converter.exe "C:\Books"
```

### Custom Output Location
```
usfm-converter.exe "C:\Books\42MRK.SFM" "C:\Output\Mark.csv"
```

### Batch with Output Folder
```
usfm-converter.exe "C:\Books" "C:\Output"
```

## Best Practices

### 1. Always Handle Exit Code 2
When you get exit code 2, **always inform the user** that their USFM file has errors. Don't silently retry with `--ignore-errors` as this may result in data loss.

**Good:**
```csharp
if (result.ExitCode == 2)
{
    var choice = MessageBox.Show(
        "USFM file has errors. Convert anyway?",
        "Warning",
        MessageBoxButtons.YesNo,
        MessageBoxIcon.Warning
    );
    
    if (choice == DialogResult.Yes)
    {
        // Retry with --ignore-errors
    }
}
```

**Bad:**
```csharp
// DON'T DO THIS - silently ignoring errors loses data
if (result.ExitCode != 0)
{
    result = ConvertFile(inputPath, ignoreErrors: true);
}
```

### 2. Parse Output for User Feedback
The output contains useful information about what went wrong:

```csharp
public ValidationError ParseValidationError(string output)
{
    // Look for error patterns like:
    // "At Point(row=272, column=180):"
    
    var match = Regex.Match(output, 
        @"At Point\(row=(\d+), column=(\d+)\):(.+)");
    
    if (match.Success)
    {
        return new ValidationError
        {
            Row = int.Parse(match.Groups[1].Value),
            Column = int.Parse(match.Groups[2].Value),
            Character = match.Groups[3].Value.Trim()
        };
    }
    
    return null;
}
```

### 3. Provide Clear User Interface

**Recommended UI Flow:**

1. User selects USFM file
2. Start conversion (without --ignore-errors)
3. If exit code = 2:
   - Show dialog: "USFM validation error detected"
   - Display error details (row, column)
   - Offer two buttons:
     - **"Fix USFM" (default)** - Cancel and let user fix
     - **"Convert Anyway"** - Retry with --ignore-errors
   - Include warning: "Some data may be lost"
4. If exit code = 1:
   - Show error dialog with details
5. If exit code = 0:
   - Show success notification
   - Optionally open CSV file

### 4. Logging and Diagnostics

Always log the full output and exit code for troubleshooting:

```csharp
Logger.Info($"Converting {inputPath}");
var result = converter.ConvertFile(inputPath);
Logger.Info($"Exit code: {result.ExitCode}");
Logger.Info($"Output:\n{result.Output}");

if (!result.Success)
{
    Logger.Error($"Conversion failed:\n{result.Errors}");
}
```

## Testing Checklist

- [ ] Test with valid USFM file → expect exit code 0
- [ ] Test with invalid USFM file → expect exit code 2
- [ ] Test with non-existent file → expect exit code 1
- [ ] Test with `--ignore-errors` on invalid file → expect exit code 0 or 1
- [ ] Test batch conversion with mixed valid/invalid files
- [ ] Verify CSV output has UTF-8 BOM encoding (opens correctly in Excel)
- [ ] Test on machine without Python installed (EXE should be standalone)

## Troubleshooting

### "File not found" error
- Ensure the path to `usfm-converter.exe` is correct
- Use absolute paths or ensure working directory is set correctly

### Exit code always 1
- Check if the input file exists
- Verify file has read permissions
- Check StandardError output for details

### Unicode/special characters not showing correctly
- The CSV uses UTF-8 with BOM encoding
- Open in modern text editors or Excel 2016+
- For older programs, may need to specify UTF-8 encoding

## Support

For issues with the converter itself, check:
- Output messages (StandardOutput)
- Error messages (StandardError)  
- Exit code
- Log files (if implemented)
