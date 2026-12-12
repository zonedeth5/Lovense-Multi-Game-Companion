# OW2 Read-only Dataset Audit

This folder contains the runnable source files. Download both \`audit_dataset.py\` and \`run_windows.ps1\` into the same local folder. The Python script is not hidden inside an archive.

## Requirements

- Python 3.10+
- Optional Pillow: \`py -3 -m pip install Pillow\`
- Windows PowerShell 5.1 or PowerShell 7

Without Pillow, SHA-256, annotation validation, and class/split counts still run. Image decoding, dimensions (except COCO dimensions present in JSON), and dHash are marked unavailable.

## Windows quick start

Open PowerShell in the folder containing both files:

\`\`\`powershell
py -3 -m pip install Pillow
Set-ExecutionPolicy -Scope Process Bypass
.\run_windows.ps1 -InputPath 'D:\datasets\ow2-v4' -OutputPath 'D:\audit-output\ow2-v4'
\`\`\`

COCO example:

\`\`\`powershell
.\run_windows.ps1 -InputPath 'D:\datasets\ow2\annotations\instances_test.json' -OutputPath 'D:\audit-output\ow2-coco'
\`\`\`

If the Python launcher \`py\` is unavailable, pass an explicit interpreter path:

\`\`\`powershell
.\run_windows.ps1 -InputPath 'D:\datasets\ow2-v4' -OutputPath 'D:\audit-output\ow2-v4' -Python 'C:\Python312\python.exe'
\`\`\`

## Output files

- \`audit.json\`: consolidated results and limitations.
- \`report.md\`: readable summary.
- \`images.csv\`: per-image split, dimensions, class presence/counts, SHA-256 and source group.
- \`objects.csv\`: normalized object geometry.
- \`issues.csv\`: missing labels/images, malformed annotations, unknown class IDs, invalid/out-of-bounds boxes and unreadable images.
- \`perceptual_candidates.csv\`: dHash near-match candidates. Human review required.

The output directory must be outside the input directory. The tool does not modify input files, delete candidates, train models, or upload media. Each export/version is audited separately. Source groups are only read from an explicit manifest; they are never inferred.

## Optional manifest

\`\`\`json
{
  "images": {
    "images/train/frame001.jpg": {"split": "train", "source_group": "recording_001"},
    "images/val/frame002.jpg": {"split": "val", "source_group": "recording_002"}
  }
}
\`\`\`

Paths are relative to the YOLO input directory or the COCO JSON's parent directory.

## Tests

\`\`\`powershell
py -3 -m unittest discover -s tests -v
py -3 -m py_compile audit_dataset.py
\`\`\`

## Known limits

- dHash is a candidate screen, not DCT pHash and not proof of duplicate source recordings.
- The default dHash threshold is uncalibrated for Overwatch images.
- Pairwise dHash comparison is skipped above 5,000 decodable images; exact SHA-256 groups are still computed.
- Cross-version comparison, source-group inference, and dataset certification are not implemented.
- Training remains blocked until real annotations, class semantics, duplicate groups, and split/source independence are reviewed.
