"""Offline wiki entry point. Commands resolve relative to the checkout."""
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent
MODULES = ('tools/build', 'tools/import', 'tools/sync', 'tools/verify',
           'server/api', 'server/mcp', 'content/casualro')


def launch(name):
    paths = [ROOT / folder for folder in MODULES]
    candidates = [p / (name + '.py') for p in paths if name.isidentifier() and (p / (name + '.py')).is_file()]
    if len(candidates) != 1:
        raise SystemExit('Unknown wiki tool: ' + name)
    sys.path[:0] = list(map(str, paths))
    runpy.run_path(str(candidates[0]), run_name='__main__')


if __name__ == '__main__':
    launch(sys.argv.pop(1) if len(sys.argv) > 1 and sys.argv[1] not in ('build', 'search') else 'wiki')
