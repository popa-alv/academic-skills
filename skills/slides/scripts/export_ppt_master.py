"""Export an approved slides project with the pinned PPT Master backend."""

import argparse
from pathlib import Path
import subprocess
import sys


REVISION = 'd8f704bc8c1552d53a8769b55d1eecd22c782042'
WORKSPACE = Path(__file__).resolve().parents[3]
DEFAULT_ENGINE = WORKSPACE / '.local' / 'ppt-master'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--native-data', action='store_true', help='Exporta los gráficos y tablas marcados como objetos nativos')
    args = parser.parse_args()
    project = args.project.resolve()
    output = args.output.resolve()
    scripts = DEFAULT_ENGINE / 'scripts'
    if not (scripts / 'svg_to_pptx.py').is_file():
        parser.error(f'PPT Master {REVISION} no encontrado en {scripts.parent}')
    pages = list((project / 'svg_output').glob('*.svg'))
    if not pages:
        parser.error(f'No hay páginas SVG en {project / "svg_output"}')
    missing_notes = [page.name for page in pages if not (project / 'notes' / f'{page.stem}.md').is_file()]
    if missing_notes:
        parser.error(f'Faltan notas para {", ".join(sorted(missing_notes))}')
    if output.suffix.lower() != '.pptx' or output.exists():
        parser.error('Indica una ruta nueva con extensión .pptx')

    commands = [
        ['svg_quality_checker.py', project, '--quick-generate', '--canonical-authoring', '--stage', 'final', '--json'],
        ['svg_to_pptx.py', project, '--quick-generate', '--with-notes', '--no-animations', '-o', output],
    ]
    if args.native_data:
        commands.insert(0, ['stamp_native_fallbacks.py', project / 'svg_output', '--write'])
        commands[-1].append('--native-charts-and-tables')
    for script, *options in commands:
        result = subprocess.run([sys.executable, '-X', 'utf8', scripts / script, *options])
        if result.returncode:
            return result.returncode
    return 0


if __name__ == '__main__':
    sys.exit(main())
