"""Build the GitHub Pages artifact from tracked static files, without altering offline files."""
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / '_site'
ENTRY = {'index.html', 'guides.html', 'lookup.html'}
PNG = re.compile(rb'assets/(?:iro|maps)/[0-9a-f]+\.png')


def public(name):
    return (name in ENTRY or name.startswith('assets/')
            or name.startswith('data/') and name.endswith(('.js', '.html'))
            or name.startswith('web/') and name.endswith(('.js', '.css')))


def stage(name):
    src, dest = ROOT / name, SITE / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if PNG.fullmatch(name.encode()):
        with Image.open(src) as im:
            if not getattr(im, 'is_animated', False):
                out = io.BytesIO()
                im.save(out, 'WEBP', lossless=True, method=2, quality=92)
                if out.tell() < src.stat().st_size:
                    dest = dest.with_name(dest.name + '.webp')
                    dest.write_bytes(out.getbuffer())
                    return name.encode()
    shutil.copyfile(src, dest)
    return None


def main():
    # Never publish untracked files, local indexes, original databases, or API sources.
    tracked = subprocess.check_output(['git', 'ls-files', '-z', '--', *sorted(ENTRY),
                                       'assets', 'web', 'data'], cwd=ROOT).decode().split('\0')
    names = {n for n in tracked if public(n)}
    if not ENTRY <= names or any((ROOT / n).is_symlink() for n in names):
        raise ValueError('Missing entry point or unexpected symlink')
    SITE.mkdir(exist_ok=False)
    assets = [n for n in names if n.startswith('assets/')]
    with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        converted = set(filter(None, pool.map(stage, assets)))

    def rewrite(match):
        key = match.group()
        if key.decode() not in names:
            raise ValueError('Missing image: ' + key.decode())
        return key + b'.webp' if key in converted else key

    for name in names.difference(assets):
        target = SITE / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(PNG.sub(rewrite, (ROOT / name).read_bytes()))
    size = sum(p.stat().st_size for p in SITE.rglob('*') if p.is_file())
    print(f'{len(names)} files, {len(converted)} lossless WebP conversions, {size:,} bytes')
    if size >= 1_000_000_000:
        raise ValueError('Pages artifact exceeds 1 GB')


if __name__ == '__main__':
    main()
