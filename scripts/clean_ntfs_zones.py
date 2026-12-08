#!/usr/bin/env python3
"""Clean Windows NTFS Zone.Identifier sidecar files safely in pure Python 3.8+."""

import argparse
import os
from pathlib import Path
import sys
from typing import List

EXCLUDED_DIRS = {".git", "node_modules", "vendor", ".metrics"}
ZONE_SUFFIX = ":Zone.Identifier"


def default_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def find_zone_files(root: Path) -> List[Path]:
    matches: List[Path] = []
    for current_dir, dirnames, filenames in os.walk(str(root)):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for name in sorted(filenames):
            if name.endswith(ZONE_SUFFIX):
                matches.append(Path(current_dir) / name)
    return matches


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Elimina archivos *:Zone.Identifier sin usar find inline."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Lista los archivos encontrados sin eliminarlos.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=default_repo_root(),
        help="Directorio raíz a escanear.",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.exists():
        print(f"❌ Directorio raíz inexistente: {root}", file=sys.stderr)
        return 1

    targets = find_zone_files(root)
    if not targets:
        print(f"✅ 0 archivos {ZONE_SUFFIX} encontrados en {root}")
        return 0

    if args.dry_run:
        print(f"🔎 [dry-run] {len(targets)} archivo(s) {ZONE_SUFFIX} detectados en {root}:")
        for item in targets:
            print(f"  - {item}")
        return 0

    removed = 0
    errors = 0
    for item in targets:
        try:
            os.unlink(str(item))
            removed += 1
            print(f"🗑️ Eliminado: {item}")
        except OSError as exc:
            errors += 1
            print(f"❌ Error eliminando {item}: {exc}", file=sys.stderr)

    print(f"✅ Limpieza completada: {removed} eliminado(s), {errors} error(es).")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
