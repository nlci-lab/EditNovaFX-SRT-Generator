#!/usr/bin/env python3
"""
Validation module for USFM and timing files.

This module provides comprehensive validation for:
- USFM files using usfm-grammar library
- Timing files with custom validation rules

Validation reports are generated in both human-readable and structured formats.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

try:
    from usfm_grammar import USFMParser
    USFM_GRAMMAR_AVAILABLE = True
except ImportError:
    USFM_GRAMMAR_AVAILABLE = False


# ============================================================
# Data Classes for Validation Results
# ============================================================

@dataclass
class ValidationIssue:
    """Represents a single validation issue."""
    severity: str  # "error", "warning", "info"
    category: str  # "format", "structure", "timing", "data"
    message: str
    line_number: Optional[int] = None
    detail: Optional[str] = None
    
    def __str__(self) -> str:
        severity_symbol = {
            "error": "[X]",
            "warning": "[!]",
            "info": "[i]"
        }
        symbol = severity_symbol.get(self.severity, "[?]")
        
        location = f"Line {self.line_number}: " if self.line_number else ""
        detail_str = f"\n    Details: {self.detail}" if self.detail else ""
        
        return f"{symbol} {self.severity.upper()}: {location}{self.message}{detail_str}"


@dataclass
class ValidationReport:
    """Comprehensive validation report for a file."""
    file_path: str
    file_type: str  # "usfm" or "timing"
    is_valid: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    warnings: List[ValidationIssue] = field(default_factory=list)
    info: List[ValidationIssue] = field(default_factory=list)
    
    @property
    def error_count(self) -> int:
        return len([i for i in self.issues if i.severity == "error"])
    
    @property
    def warning_count(self) -> int:
        return len([i for i in self.issues if i.severity == "warning"]) + len(self.warnings)
    
    @property
    def info_count(self) -> int:
        return len([i for i in self.issues if i.severity == "info"]) + len(self.info)
    
    def add_issue(self, issue: ValidationIssue) -> None:
        """Add an issue to the appropriate list."""
        if issue.severity == "error":
            self.issues.append(issue)
            self.is_valid = False
        elif issue.severity == "warning":
            self.warnings.append(issue)
        elif issue.severity == "info":
            self.info.append(issue)
    
    def get_summary(self) -> str:
        """Get a one-line summary of the validation result."""
        if self.is_valid and not self.warnings:
            return f"[+] {self.file_type.upper()} validation passed"
        elif self.is_valid:
            return f"[!] {self.file_type.upper()} validation passed with {self.warning_count} warning(s)"
        else:
            return f"[-] {self.file_type.upper()} validation failed with {self.error_count} error(s)"
    
    def generate_report(self, verbose: bool = True) -> str:
        """Generate a formatted validation report."""
        lines = []
        lines.append("=" * 60)
        lines.append(f"Validation Report: {Path(self.file_path).name}")
        lines.append("=" * 60)
        lines.append(f"File Type: {self.file_type.upper()}")
        lines.append(f"Status: {'VALID' if self.is_valid else 'INVALID'}")
        lines.append(f"Errors: {self.error_count}")
        lines.append(f"Warnings: {self.warning_count}")
        lines.append(f"Info: {self.info_count}")
        lines.append("")
        
        # Display issues by severity
        all_issues = self.issues + self.warnings + self.info
        
        if not all_issues:
            lines.append("[+] No issues found!")
        else:
            if self.issues:
                lines.append("ERRORS:")
                lines.append("-" * 60)
                for issue in self.issues:
                    lines.append(str(issue))
                    if verbose and issue.detail:
                        lines.append("")
                lines.append("")
            
            if self.warnings:
                lines.append("WARNINGS:")
                lines.append("-" * 60)
                for issue in self.warnings:
                    lines.append(str(issue))
                    if verbose and issue.detail:
                        lines.append("")
                lines.append("")
            
            if verbose and self.info:
                lines.append("INFORMATION:")
                lines.append("-" * 60)
                for issue in self.info:
                    lines.append(str(issue))
                    if verbose and issue.detail:
                        lines.append("")
                lines.append("")
        
        lines.append("=" * 60)
        return "\n".join(lines)


# ============================================================
# USFM Validation
# ============================================================

class USFMValidator:
    """Validates USFM files using usfm-grammar library."""
    
    def __init__(self):
        if not USFM_GRAMMAR_AVAILABLE:
            raise ImportError(
                "usfm-grammar library is not installed. "
                "Install it with: pip install usfm-grammar==3.1.2"
            )
    
    def validate(self, file_path: str) -> ValidationReport:
        """
        Validate a USFM file.
        
        Args:
            file_path: Path to the USFM file
            
        Returns:
            ValidationReport with validation results
        """
        report = ValidationReport(
            file_path=file_path,
            file_type="usfm",
            is_valid=True
        )
        
        # Check if file exists
        if not Path(file_path).exists():
            report.add_issue(ValidationIssue(
                severity="error",
                category="file",
                message=f"File not found: {file_path}"
            ))
            return report
        
        try:
            # Read the USFM file
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                usfm_content = f.read()
            
            # Basic checks
            if not usfm_content.strip():
                report.add_issue(ValidationIssue(
                    severity="error",
                    category="structure",
                    message="File is empty"
                ))
                return report
            
            # Parse with usfm-grammar
            parser = USFMParser(usfm_content)
            
            # Check for parsing errors
            if parser.errors:
                for error in parser.errors:
                    report.add_issue(ValidationIssue(
                        severity="error",
                        category="format",
                        message="USFM parsing error",
                        detail=str(error)
                    ))
            
            # Validate structure
            self._validate_structure(usfm_content, report)
            
            # Additional checks
            self._validate_markers(usfm_content, report)
            
        except Exception as e:
            report.add_issue(ValidationIssue(
                severity="error",
                category="format",
                message=f"Failed to validate USFM file: {str(e)}"
            ))
        
        return report
    
    def _validate_structure(self, content: str, report: ValidationReport) -> None:
        """Validate basic USFM structure."""
        lines = content.split('\n')
        
        # Check for book identifier
        has_id = False
        for i, line in enumerate(lines, 1):
            if line.strip().startswith('\\id'):
                has_id = True
                # Validate ID format
                parts = line.strip().split(maxsplit=1)
                if len(parts) < 2:
                    report.add_issue(ValidationIssue(
                        severity="error",
                        category="structure",
                        message="\\id marker must include book code",
                        line_number=i
                    ))
                break
        
        if not has_id:
            report.add_issue(ValidationIssue(
                severity="error",
                category="structure",
                message="Missing \\id marker (required for all USFM files)"
            ))
    
    def _validate_markers(self, content: str, report: ValidationReport) -> None:
        """Validate USFM markers."""
        lines = content.split('\n')
        
        # Track open markers
        open_markers = []
        
        for i, line in enumerate(lines, 1):
            # Check for unclosed markers
            # Find all markers with asterisks
            closing_markers = re.findall(r'\\\w+\*', line)
            opening_markers = re.findall(r'\\(\w+)(?!\*)', line)
            
            # Some markers that should have closing pairs
            paired_markers = {'f', 'x', 'fe', 'fk', 'fq', 'fqa', 'fl', 'fw', 'fp', 'fv', 'ft'}
            
            for marker in opening_markers:
                if marker in paired_markers:
                    closing = f'\\{marker}*'
                    if closing not in line:
                        if i < len(lines):  # Check next line
                            report.add_issue(ValidationIssue(
                                severity="warning",
                                category="structure",
                                message=f"Marker \\{marker} may be missing closing \\{marker}*",
                                line_number=i
                            ))


# ============================================================
# Timing File Validation
# ============================================================

@dataclass
class TimingEntry:
    """Represents a parsed timing entry."""
    segment_id: str
    timestamp: str
    verse_num: Optional[int] = None
    line_number: int = 0
    
    def get_timestamp_seconds(self) -> Optional[float]:
        """Convert timestamp to seconds for comparison."""
        try:
            # Support multiple formats: HH:MM:SS.mmm, MM:SS.mmm, SS.mmm
            parts = self.timestamp.split(':')
            if len(parts) == 3:  # HH:MM:SS.mmm
                h, m, s = parts
                return float(h) * 3600 + float(m) * 60 + float(s)
            elif len(parts) == 2:  # MM:SS.mmm
                m, s = parts
                return float(m) * 60 + float(s)
            elif len(parts) == 1:  # SS.mmm
                return float(parts[0])
            return None
        except (ValueError, AttributeError):
            return None


class TimingFileValidator:
    """Validates timing files with custom rules."""
    
    # Regex patterns for timing file formats
    TIMESTAMP_PATTERNS = [
        r'^\d{1,2}:\d{2}:\d{2}\.\d{3}$',  # HH:MM:SS.mmm
        r'^\d{1,2}:\d{2}\.\d{3}$',         # MM:SS.mmm
        r'^\d+\.\d{3}$',                   # SS.mmm
    ]
    
    def validate(self, file_path: str, expected_chapter: Optional[int] = None) -> ValidationReport:
        """
        Validate a timing file.
        
        Args:
            file_path: Path to the timing file
            expected_chapter: Expected chapter number (extracted from filename)
            
        Returns:
            ValidationReport with validation results
        """
        report = ValidationReport(
            file_path=file_path,
            file_type="timing",
            is_valid=True
        )
        
        # Check if file exists
        if not Path(file_path).exists():
            report.add_issue(ValidationIssue(
                severity="error",
                category="file",
                message=f"File not found: {file_path}"
            ))
            return report
        
        try:
            # Read timing file
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                lines = f.readlines()
            
            if not lines:
                report.add_issue(ValidationIssue(
                    severity="error",
                    category="structure",
                    message="Timing file is empty"
                ))
                return report
            
            # Parse entries
            entries = self._parse_entries(lines, report)
            
            if not entries:
                report.add_issue(ValidationIssue(
                    severity="error",
                    category="structure",
                    message="No valid timing entries found"
                ))
                return report
            
            # Validate entries
            self._validate_timestamps(entries, report)
            self._validate_order(entries, report)
            self._validate_segments(entries, report)
            
            # Validate chapter number if provided
            if expected_chapter is not None:
                self._validate_chapter(file_path, expected_chapter, report)
            
            # Add info about file
            report.add_issue(ValidationIssue(
                severity="info",
                category="data",
                message=f"Found {len(entries)} timing entries"
            ))
            
        except Exception as e:
            report.add_issue(ValidationIssue(
                severity="error",
                category="format",
                message=f"Failed to validate timing file: {str(e)}"
            ))
        
        return report
    
    def _parse_entries(self, lines: List[str], report: ValidationReport) -> List[TimingEntry]:
        """Parse timing entries from file lines."""
        entries = []
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Expected format: segment_id timestamp
            # Example: 1a 00:00:01.234
            parts = line.split()
            
            if len(parts) < 2:
                report.add_issue(ValidationIssue(
                    severity="error",
                    category="format",
                    message="Invalid timing entry format (expected: segment_id timestamp)",
                    line_number=i,
                    detail=f"Line content: {line}"
                ))
                continue
            
            segment_id = parts[0]
            timestamp = parts[1]
            
            # Validate timestamp format
            if not self._is_valid_timestamp(timestamp):
                report.add_issue(ValidationIssue(
                    severity="error",
                    category="format",
                    message=f"Invalid timestamp format: {timestamp}",
                    line_number=i,
                    detail="Expected format: HH:MM:SS.mmm, MM:SS.mmm, or SS.mmm"
                ))
                continue
            
            # Extract verse number from segment_id if present
            verse_num = None
            match = re.match(r'^(\d+)', segment_id)
            if match:
                verse_num = int(match.group(1))
            
            entries.append(TimingEntry(
                segment_id=segment_id,
                timestamp=timestamp,
                verse_num=verse_num,
                line_number=i
            ))
        
        return entries
    
    def _is_valid_timestamp(self, timestamp: str) -> bool:
        """Check if timestamp matches any valid format."""
        return any(re.match(pattern, timestamp) for pattern in self.TIMESTAMP_PATTERNS)
    
    def _validate_timestamps(self, entries: List[TimingEntry], report: ValidationReport) -> None:
        """Validate timestamp values."""
        for entry in entries:
            seconds = entry.get_timestamp_seconds()
            
            if seconds is None:
                report.add_issue(ValidationIssue(
                    severity="error",
                    category="timing",
                    message=f"Could not parse timestamp: {entry.timestamp}",
                    line_number=entry.line_number
                ))
                continue
            
            if seconds < 0:
                report.add_issue(ValidationIssue(
                    severity="error",
                    category="timing",
                    message=f"Negative timestamp: {entry.timestamp}",
                    line_number=entry.line_number
                ))
    
    def _validate_order(self, entries: List[TimingEntry], report: ValidationReport) -> None:
        """Validate that timestamps are in ascending order."""
        prev_seconds = -1
        
        for entry in entries:
            seconds = entry.get_timestamp_seconds()
            
            if seconds is None:
                continue
            
            if seconds < prev_seconds:
                report.add_issue(ValidationIssue(
                    severity="warning",
                    category="timing",
                    message=f"Timestamp out of order: {entry.timestamp}",
                    line_number=entry.line_number,
                    detail=f"Previous timestamp was at {prev_seconds:.3f}s"
                ))
            
            prev_seconds = seconds
    
    def _validate_segments(self, entries: List[TimingEntry], report: ValidationReport) -> None:
        """Validate segment IDs."""
        seen_segments = set()
        
        for entry in entries:
            if entry.segment_id in seen_segments:
                report.add_issue(ValidationIssue(
                    severity="warning",
                    category="data",
                    message=f"Duplicate segment ID: {entry.segment_id}",
                    line_number=entry.line_number
                ))
            seen_segments.add(entry.segment_id)
            
            # Validate segment ID format
            if not re.match(r'^\d+[a-z]?$', entry.segment_id):
                report.add_issue(ValidationIssue(
                    severity="warning",
                    category="format",
                    message=f"Unusual segment ID format: {entry.segment_id}",
                    line_number=entry.line_number,
                    detail="Expected format: number or number+letter (e.g., 1, 1a, 1b)"
                ))
    
    def _validate_chapter(self, file_path: str, expected_chapter: int, report: ValidationReport) -> None:
        """Validate chapter number in filename."""
        filename = Path(file_path).name
        
        # Try to extract chapter number from filename
        # Common patterns: C01-, ch01-, chapter01-, -01-
        chapter_patterns = [
            r'[Cc](\d+)',
            r'ch(?:apter)?[_\-]?(\d+)',
            r'[_\-](\d+)[_\-]'
        ]
        
        found_chapter = None
        for pattern in chapter_patterns:
            match = re.search(pattern, filename)
            if match:
                found_chapter = int(match.group(1))
                break
        
        if found_chapter is not None and found_chapter != expected_chapter:
            report.add_issue(ValidationIssue(
                severity="warning",
                category="data",
                message=f"Chapter mismatch: filename suggests chapter {found_chapter}, expected {expected_chapter}",
                detail=f"Filename: {filename}"
            ))


# ============================================================
# Batch Validation
# ============================================================

class BatchValidator:
    """Validates multiple files and generates summary reports."""
    
    def __init__(self):
        self.usfm_validator = None
        self.timing_validator = TimingFileValidator()
        
        if USFM_GRAMMAR_AVAILABLE:
            self.usfm_validator = USFMValidator()
    
    def validate_conversion(
        self,
        usfm_file: str,
        timing_files: List[str],
        verbose: bool = True
    ) -> Tuple[List[ValidationReport], bool]:
        """
        Validate all files for a conversion job.
        
        Args:
            usfm_file: Path to USFM file
            timing_files: List of timing file paths
            verbose: Whether to print reports
            
        Returns:
            Tuple of (list of reports, overall validity)
        """
        reports = []
        all_valid = True
        
        # Validate USFM file
        if self.usfm_validator:
            print(f"\n[*] Validating USFM file: {Path(usfm_file).name}")
            usfm_report = self.usfm_validator.validate(usfm_file)
            reports.append(usfm_report)
            
            if verbose:
                print(usfm_report.get_summary())
            
            if not usfm_report.is_valid:
                all_valid = False
                if verbose:
                    print(usfm_report.generate_report(verbose=True))
        else:
            print("[!] WARNING: usfm-grammar not available, skipping USFM validation")
        
        # Validate timing files
        print(f"\n[*] Validating {len(timing_files)} timing file(s)...")
        
        for timing_file in timing_files:
            # Extract expected chapter from filename
            filename = Path(timing_file).name
            chapter_match = re.search(r'[Cc]?(\d+)', filename)
            expected_chapter = int(chapter_match.group(1)) if chapter_match else None
            
            timing_report = self.timing_validator.validate(timing_file, expected_chapter)
            reports.append(timing_report)
            
            if verbose:
                status = timing_report.get_summary()
                print(f"  {status} - {Path(timing_file).name}")
            
            if not timing_report.is_valid:
                all_valid = False
                if verbose and timing_report.error_count > 0:
                    print(timing_report.generate_report(verbose=False))
        
        return reports, all_valid
    
    def generate_summary(self, reports: List[ValidationReport]) -> str:
        """Generate a summary of all validation reports."""
        lines = []
        lines.append("\n" + "=" * 60)
        lines.append("VALIDATION SUMMARY")
        lines.append("=" * 60)
        
        total_errors = sum(r.error_count for r in reports)
        total_warnings = sum(r.warning_count for r in reports)
        valid_count = sum(1 for r in reports if r.is_valid)
        
        lines.append(f"Total files validated: {len(reports)}")
        lines.append(f"Valid files: {valid_count}/{len(reports)}")
        lines.append(f"Total errors: {total_errors}")
        lines.append(f"Total warnings: {total_warnings}")
        lines.append("")
        
        if total_errors == 0:
            lines.append("[+] All files passed validation!")
        else:
            lines.append("[-] Validation failed. Please fix the errors above.")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)


# ============================================================
# Convenience Functions
# ============================================================

def validate_usfm(file_path: str, verbose: bool = True) -> ValidationReport:
    """Validate a USFM file and optionally print the report."""
    validator = USFMValidator()
    report = validator.validate(file_path)
    
    if verbose:
        print(report.generate_report())
    
    return report


def validate_timing(file_path: str, verbose: bool = True) -> ValidationReport:
    """Validate a timing file and optionally print the report."""
    validator = TimingFileValidator()
    report = validator.validate(file_path)
    
    if verbose:
        print(report.generate_report())
    
    return report


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python validator.py <file_path>")
        print("  Validates USFM or timing file based on extension")
        sys.exit(1)
    
    file_path = sys.argv[1]
    file_ext = Path(file_path).suffix.lower()
    
    if file_ext in ['.sfm', '.usfm']:
        if not USFM_GRAMMAR_AVAILABLE:
            print("ERROR: usfm-grammar library not installed")
            print("Install with: pip install usfm-grammar==3.1.2")
            sys.exit(1)
        validate_usfm(file_path)
    elif file_ext in ['.txt', '.timing']:
        validate_timing(file_path)
    else:
        print(f"Unknown file type: {file_ext}")
        print("Supported: .sfm, .usfm, .txt, .timing")
        sys.exit(1)
