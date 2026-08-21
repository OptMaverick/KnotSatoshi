#!/usr/bin/env python3
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {'.git', 'build', '.knot-lab', '__pycache__'}
TEXT_EXTS = {'.py', '.sh', '.md', '.json', '.yml', '.yaml', '.txt', '.toml', '.ini', '.cfg', ''}
PATTERNS = {
    'PEM private key': re.compile(r'-----BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY-----'),
    'extended private key': re.compile(r'\b(?:xprv|tprv)[1-9A-HJ-NP-Za-km-z]{20,}\b'),
    'WIF-like secret': re.compile(r'\b[5KLc][1-9A-HJ-NP-Za-km-z]{50,51}\b'),
}

issues = []
for path in ROOT.rglob('*'):
    if not path.is_file() or any(part in SKIP_PARTS for part in path.parts):
        continue
    if path.suffix.lower() not in TEXT_EXTS:
        continue
    try:
        text = path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        continue
    for label, pattern in PATTERNS.items():
        if pattern.search(text):
            issues.append(f'{path.relative_to(ROOT)}: {label}')

if issues:
    print('Secret audit: FAIL')
    for issue in issues:
        print('  ' + issue)
    raise SystemExit(1)
print('Secret audit: PASS')
