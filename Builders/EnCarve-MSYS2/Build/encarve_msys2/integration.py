from __future__ import annotations

from pathlib import Path

PROFILE_LOADER = r'''

# ============================================================
# EnCarve - Load MSYS2 Custom Profile
# ============================================================
# The profile itself remains in EnCarve-Base so the two modules
# stay independent and the MSYS2 ISO can remain read-only.
if [[ -n "${ENCARVE_BASE:-}" ]] && command -v cygpath >/dev/null 2>&1; then
    encarve_base_path="$(cygpath -u "$ENCARVE_BASE")"
    encarve_profile="$encarve_base_path/_Toolchains/msys2-profile.sh"
    if [[ -f "$encarve_profile" ]]; then
        source "$encarve_profile"
    else
        echo "[EnCarve] WARNING: MSYS2 profile not found: $encarve_profile" >&2
    fi
    unset encarve_base_path encarve_profile
else
    echo "[EnCarve] WARNING: ENCARVE_BASE is not defined; custom profile not loaded." >&2
fi
# End EnCarve profile loader
'''


def install_profile_loader(msys_root: Path) -> bool:
    profile = msys_root / "etc" / "profile"
    if not profile.is_file():
        raise RuntimeError(f"MSYS2 /etc/profile not found: {profile}")
    content = profile.read_text(encoding="utf-8", errors="replace")
    if "EnCarve - Load MSYS2 Custom Profile" in content:
        return False
    with profile.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("\n")
        stream.write(PROFILE_LOADER)
        stream.write("\n")
    return True
