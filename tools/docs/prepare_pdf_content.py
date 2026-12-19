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
PACKAGE_STEP_HEADING = "4. **Install the required packages.**"


def _find_package_command_block(markdown: str) -> "_OffsetMatch":
    """Find the bash block belonging to the numbered package-install step."""
    heading = re.search(
        rf"(?m)^[ \t]*{re.escape(PACKAGE_STEP_HEADING)}(?:[ \t]+.*)?$",
        markdown,
    )
    if heading is None:
        raise ValueError(
            f"Could not locate the MSYS2 package-install step: "
            f"{PACKAGE_STEP_HEADING!r}."
        )

    # Do not drift into a later step if the expected command is missing.
    next_step = re.search(
        r"(?m)^[ \t]*5\.\s",
        markdown[heading.end():],
    )
    section_end = heading.end() + next_step.start() if next_step else len(markdown)
    section = markdown[heading.end():section_end]
    block = re.search(
        r"(?ms)(^[ \t]*```bash[ \t]*\n)(.*?)(\n[ \t]*```[ \t]*$)",
        section,
    )
    if block is None:
        raise ValueError(
            "Could not locate a fenced bash command within the MSYS2 "
            "package-install step."
        )

    # Rebase the match offsets to the original Markdown string.
    start = heading.end() + block.start()
    end = heading.end() + block.end()
    return _OffsetMatch(
        start, end, block.group(1), block.group(2), block.group(3)
    )


class _OffsetMatch:
    def __init__(self, start: int, end: int, prefix: str, body: str, suffix: str):
        self.start_offset = start
        self.end_offset = end
        self.prefix = prefix
        self.body = body
        self.suffix = suffix

    def start(self, group: int = 0) -> int:
        return self.start_offset if group == 0 else self.start_offset + len(self.prefix)

    def end(self, group: int = 0) -> int:
        return self.end_offset if group == 0 else self.end_offset - len(self.suffix)


def prepare_documentation(docs_root: Path) -> bool:
    """Wrap the MSYS2 package command at package boundaries in staged docs only."""
    readme = docs_root / "EnCarve-MSYS2" / "README.md"
    if not readme.is_file():
        raise FileNotFoundError(f"Staged MSYS2 documentation not found: {readme}")

    markdown = readme.read_text(encoding="utf-8")
    match = _find_package_command_block(markdown)

    current = match.body
    replacement = PACKAGE_COMMAND
    for package in REQUIRED_PACKAGES:
        if package not in replacement:
            raise AssertionError(f"Internal package command is missing {package}.")

    lines = replacement.splitlines()
    if any(len(line) > MAX_CODE_LINE_LENGTH for line in lines):
        raise AssertionError("Prepared pacman command exceeds the PDF code-line width.")

    if current.strip() == replacement.strip():
        return False

    updated = markdown[: match.start(1)] + replacement + markdown[match.end(1) :]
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
