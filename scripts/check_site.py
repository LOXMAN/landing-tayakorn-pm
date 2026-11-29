#!/usr/bin/env python3
"""Check the static landing site using only the Python standard library."""

import html
import re
import struct
import subprocess
import sys
import zlib
from pathlib import Path
from urllib.parse import unquote, urlsplit


ALLOWED = {
    '.gitignore', '.nojekyll', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md',
    'LICENSE', 'README.md', 'index.html',
    'assets/06-orca-decisions.jpg',
    'assets/07-orca-bot-team.jpg',
    'assets/fonts/GoogleSans-Bold.ttf',
    'assets/fonts/GoogleSans-Medium.ttf',
    'assets/fonts/GoogleSans-Regular.ttf',
    'assets/fonts/IBMPlexSansThai-Bold.ttf',
    'assets/fonts/IBMPlexSansThai-Medium.ttf',
    'assets/fonts/IBMPlexSansThai-Regular.ttf',
    'assets/fonts/IBMPlexSansThai-SemiBold.ttf',
    'assets/fonts/OFL-GoogleSans.txt',
    'assets/fonts/OFL-IBMPlexSansThai.txt',
    'assets/s01-pm-workspace-codex.png',
    'assets/s03-dev-to-plan-codex.png',
    'assets/s03-wms-warehouse.jpg',
    'assets/s07-before-after-check-codex.png',
    'assets/s08-ai-4roles-codex.png',
    'assets/s08-fde-onsite-codex.png',
    'assets/s10-my-goals-codex.png',
    'assets/tayakorn-srisoem-pm-khaojai-it-resume.pdf',
    'scripts/check_site.py',
}

ALLOWED_EXTERNAL = {
    'https://loxman.github.io/presentation-tayakorn-pm/',
    'https://www.clicknext.com/',
    'https://www.softsquaregroup.com/',
    'https://www.mologtech.com/',
    'https://canscloud.com/',
}

ALLOWED_CONTACT = {
    'mailto:tayakorn.srisurm@gmail.com',
    'tel:0653541939',
}

PNG_ALLOWED_CHUNKS = {b'IHDR', b'PLTE', b'tRNS', b'IDAT', b'IEND'}
JPEG_ALLOWED_MARKERS = (
    {0xE0, 0xDB, 0xC4, 0xDD}
    | {m for m in range(0xC0, 0xD0) if m not in (0xC4, 0xC8, 0xCC)}
)
UNSUPPORTED_IMAGE_EXTS = {
    '.gif', '.webp', '.heic', '.heif', '.tif', '.tiff', '.bmp', '.avif',
}
MACHINE_PATH = re.compile(r'/(?:Users|home)/|[A-Za-z]:\\|file:' + '/' * 2)
FAVICON_RE = re.compile(r'<link\b[^>]*\brel="icon"[^>]*\bhref="data:image/svg\+xml,', re.I)


def check_png_chunks(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('invalid PNG signature')
    pos = 8
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError('truncated PNG chunk')
        length, ctype = struct.unpack('>I4s', data[pos:pos + 8])
        end = pos + 12 + length
        if end > len(data):
            raise ValueError(f'truncated PNG chunk {ctype!r}')
        payload = data[pos + 8:pos + 8 + length]
        crc_expected = struct.unpack('>I', data[pos + 8 + length:end])[0]
        if (zlib.crc32(ctype + payload) & 0xFFFFFFFF) != crc_expected:
            raise ValueError(f'PNG CRC mismatch in {ctype!r}')
        if ctype not in PNG_ALLOWED_CHUNKS:
            raise ValueError(f'disallowed PNG chunk {ctype.decode("ascii", "replace")}')
        if ctype == b'IEND':
            seen_iend = True
            pos = end
            break
        pos = end
    if not seen_iend or pos != len(data):
        raise ValueError('missing PNG IEND or trailing bytes')


def check_jpeg_segments(data):
    if data[:2] != b'\xff\xd8':
        raise ValueError('invalid JPEG signature')
    pos = 2
    while pos < len(data):
        if data[pos] != 0xff:
            raise ValueError('invalid JPEG marker')
        while pos < len(data) and data[pos] == 0xff:
            pos += 1
        if pos >= len(data):
            raise ValueError('truncated JPEG marker')
        marker = data[pos]
        pos += 1
        if marker == 0xd9:
            if pos != len(data):
                raise ValueError('trailing bytes after JPEG EOI')
            return
        if marker == 0x01 or 0xd0 <= marker <= 0xd7:
            continue
        if pos + 2 > len(data):
            raise ValueError('truncated JPEG segment length')
        size = int.from_bytes(data[pos:pos + 2], 'big')
        if size < 2 or pos + size > len(data):
            raise ValueError('invalid JPEG segment length')
        if marker == 0xda:
            pos += size
            while pos < len(data):
                ff = data.find(b'\xff', pos)
                if ff == -1:
                    raise ValueError('missing JPEG EOI')
                pos = ff + 1
                while pos < len(data) and data[pos] == 0xff:
                    pos += 1
                if pos >= len(data):
                    raise ValueError('truncated JPEG marker')
                scan_marker = data[pos]
                pos += 1
                if scan_marker == 0x00 or 0xd0 <= scan_marker <= 0xd7:
                    continue
                if scan_marker == 0xd9:
                    if pos != len(data):
                        raise ValueError('trailing bytes after JPEG EOI')
                    return
                pos -= 2
                break
            else:
                raise ValueError('missing JPEG EOI')
            continue
        payload = data[pos + 2:pos + size]
        if marker == 0xe2:
            if not payload.startswith(b'ICC_PROFILE\x00'):
                raise ValueError('disallowed JPEG APP2 segment')
        elif marker not in JPEG_ALLOWED_MARKERS:
            raise ValueError(f'disallowed JPEG marker 0x{marker:02X}')
        pos += size
    raise ValueError('missing JPEG image data')


def repo_files(root):
    if (root / '.git').exists():
        raw = subprocess.check_output(
            ['git', '-C', str(root), 'ls-files', '-z'],
            stderr=subprocess.DEVNULL,
        )
        untracked_raw = subprocess.check_output(
            ['git', '-C', str(root), 'ls-files', '--others', '--exclude-standard', '-z'],
            stderr=subprocess.DEVNULL,
        )
        unstaged_raw = subprocess.check_output(
            ['git', '-C', str(root), 'diff', '--name-only', '-z'],
            stderr=subprocess.DEVNULL,
        )
        files = {p.decode() for p in raw.split(b'\x00') if p}
        untracked = {p.decode() for p in untracked_raw.split(b'\x00') if p}
        unstaged = {p.decode() for p in unstaged_raw.split(b'\x00') if p}
        return files, untracked, unstaged, True
    files = {
        p.relative_to(root).as_posix()
        for p in root.rglob('*')
        if p.is_file() and '.git' not in p.relative_to(root).parts
    }
    return files, set(), set(), False


def read_blob(root, name, has_git):
    if has_git:
        return subprocess.check_output(
            ['git', '-C', str(root), 'cat-file', 'blob', ':' + name],
            stderr=subprocess.DEVNULL,
        )
    return (root / name).read_bytes()


def check(root):
    errors = []
    files, untracked, unstaged, has_git = repo_files(root)
    errors.extend('missing file: ' + p for p in sorted(ALLOWED - files))
    errors.extend('extra file: ' + p for p in sorted(files - ALLOWED))
    errors.extend(
        f'untracked file (git add {p} or remove): {p}' for p in sorted(untracked)
    )
    errors.extend(
        f'unstaged changes (git add {p}): {p}' for p in sorted(unstaged)
    )

    text = (
        read_blob(root, 'index.html', has_git).decode('utf-8')
        if 'index.html' in files
        else ''
    )
    if '<meta name="robots" content="noindex"' not in text:
        errors.append('missing robots noindex meta')
    if not FAVICON_RE.search(text):
        errors.append('missing inline SVG favicon link')
    if 'robots.txt' in files or (root / 'robots.txt').exists():
        errors.append('robots.txt must be absent')

    root_resolved = root.resolve()
    refs = re.findall(
        r'''\b(?:src|href)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))|url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)''',
        text, re.I,
    )
    for reference in sorted({html.unescape(next((v for v in row if v), '')).strip()
                             for row in refs}):
        if not reference or reference.startswith('#'):
            continue
        if reference.startswith('../') or '/../' in reference:
            errors.append('parent-relative reference disallowed: ' + reference)
            continue
        parsed = urlsplit(reference)
        scheme = parsed.scheme.lower()
        if scheme == 'data':
            continue
        if scheme in ('http', 'https'):
            if reference not in ALLOWED_EXTERNAL:
                errors.append('disallowed external URL: ' + reference)
            continue
        if scheme in ('mailto', 'tel'):
            if reference not in ALLOWED_CONTACT:
                errors.append('disallowed contact URL: ' + reference)
            continue
        path = unquote(parsed.path)
        target = (root / path).resolve()
        if not target.is_relative_to(root_resolved):
            errors.append('missing or outside relative target: ' + reference)
        else:
            rel = target.relative_to(root_resolved).as_posix()
            if rel in files:
                pass
            elif target.is_file():
                errors.append('unstaged relative target (git add required): ' + reference)
            else:
                errors.append('missing or outside relative target: ' + reference)

    for name in sorted(files):
        if not has_git and not (root / name).is_file():
            errors.append('file unavailable: ' + name)
            continue
        try:
            data = read_blob(root, name, has_git)
        except (OSError, subprocess.SubprocessError):
            errors.append('file unavailable: ' + name)
            continue
        if len(data) > 50 * 1024 * 1024:
            errors.append('file exceeds 50 MiB: ' + name)
        suffix = Path(name).suffix.lower()
        is_png = data.startswith(b'\x89PNG\r\n\x1a\n')
        is_jpeg = data.startswith(b'\xff\xd8')
        if suffix not in ({'.ttf', '.png', '.jpg', '.jpeg', '.pdf'} | UNSUPPORTED_IMAGE_EXTS) and not is_png and not is_jpeg:
            try:
                decoded = data.decode('utf-8')
            except UnicodeDecodeError:
                decoded = None
            if decoded is not None and MACHINE_PATH.search(decoded):
                errors.append('machine path in text: ' + name)
        if suffix in UNSUPPORTED_IMAGE_EXTS:
            errors.append('unsupported image format: ' + name)
        if is_png or suffix == '.png':
            try:
                check_png_chunks(data)
            except ValueError as exc:
                errors.append('PNG metadata check failed: ' + name + ': ' + str(exc))
        elif is_jpeg or suffix in ('.jpg', '.jpeg'):
            try:
                check_jpeg_segments(data)
            except ValueError as exc:
                errors.append('JPEG metadata check failed: ' + name + ': ' + str(exc))

    if 'LICENSE' not in files:
        errors.append('LICENSE missing')
    if len([f for f in files if f.startswith('assets/fonts/OFL-') and f.endswith('.txt')]) != 2:
        errors.append('expected two font license files')

    for error in errors:
        print('FAIL:', error)
    print(f'Checked {len(files)} files; {len(errors)} errors')
    return 1 if errors else 0


if __name__ == '__main__':
    try:
        sys.exit(check(Path(__file__).resolve().parents[1]))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print('FAIL:', exc)
        sys.exit(1)
