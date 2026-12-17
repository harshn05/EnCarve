from __future__ import annotations

import argparse
import re
from pathlib import Path


PACKAGE_COMMAND = """    pacman -S \\
      axel make tree bc bison diffutils dos2unix flex m4 patch \\
      sharutils zip unrar \\
      mingw-w64-ucrt-x86_64-{vtk,itk,muparser,armadillo,cmake-gui,\\
      gcc,gcc-fortran,qt6,cli11,openvr,anari-sdk,boost,seacas,\\
      adios2,gl2ps,proj,openslide,eigen3,utf8cpp,exprtk,\\
      nlohmann-json,gtest,wxwidgets3.2,git-gui,graphviz,\\
      doxygen,ntldd,opencv,upx,octave,codeblocks,toolchain,\\
      qt-creator,indent,putty,clang,clang-tools-extra,llvm-openmp,\\
      conduit}"""

REQUIRED_PACKAGES = (
    "gcc-fortran",
    "anari-sdk",
    "git-gui",
    "clang-tools-extra",
    "llvm-openmp",
    "conduit",
)
MAX_CODE_LINE_LENGTH = 68


def prepare_documentation(docs_root: Path) -> bool:
    """Wrap the MSYS2 package command at package boundaries in staged docs only."""
    readme = docs_root / "EnCarve-MSYS2" / "README.md"
    if not readme.is_file():
        raise FileNotFoundError(f"Staged MSYS2 documentation not found: {readme}")

    markdown = readme.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(?ms)(Install these packages:\s*\n\s*```bash\s*\n)(.*?)(\n\s*```)",
    )
    match = pattern.search(markdown)
    if match is None:
        raise ValueError("Could not locate the fenced 'Install these packages' command.")

    current = match.group(2)
    replacement = PACKAGE_COMMAND
    for package in REQUIRED_PACKAGES:
        if package not in replacement:
            raise AssertionError(f"Internal package command is missing {package}.")

    lines = replacement.splitlines()
    if any(len(line) > MAX_CODE_LINE_LENGTH for line in lines):
        raise AssertionError("Prepared pacman command exceeds the PDF code-line width.")

    if current.strip() == replacement.strip():
        return False

    updated = markdown[: match.start(2)] + replacement + markdown[match.end(2) :]
    readme.write_text(updated, encoding="utf-8", newline="\n")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prepare long package commands for reliable PDF rendering."
    )
    parser.add_argument("--docs-root", type=Path, default=Path("docs"))
    args = parser.parse_args()

    changed = prepare_documentation(args.docs_root)
    print(
        "Prepared the MSYS2 package command for PDF rendering."
        if changed
        else "MSYS2 package command already has PDF-safe wrapping."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
