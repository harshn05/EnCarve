# EnCarve-MSYS2

EnCarve-MSYS2 is the portable MSYS2 UCRT64 development environment used by EnCarve for native Windows development.

## Current workflow: use the EnCarve-MSYS2 Builder

Before the EnCarve-MSYS2 Builder was introduced, this runtime was assembled manually. The process involved installing MSYS2, configuring its shell profile, updating the package database and system, installing the required MSYS2 and UCRT64 packages, cleaning up unnecessary files, applying ITK/HDF5 compatibility patches, and correcting the placement of the ITK MINC2 runtime DLL.

Those steps are retained below as a record of the original manual setup and as a reference for understanding how the environment was assembled and customized.

**The manual procedure is no longer the recommended way to create an EnCarve-MSYS2 runtime.** The EnCarve-MSYS2 Builder now performs the corresponding setup and integration tasks automatically, including fresh MSYS2 extraction, pacman keyring initialization and population, system updates, configured package installation, the EnCarve profile loader, ITK/HDF5 patches, MINC2 runtime DLL correction, validation, and third-party notices.

For current builds, use the [EnCarve-MSYS2 Builder documentation](../Builders/EnCarve-MSYS2/README.md).

From the repository root, preview and build the Minimal runtime:

```bat
Builders\EnCarve-MSYS2\Build\Build.cmd plan
Builders\EnCarve-MSYS2\Build\Build.cmd build
```

To build the complete configured package inventory and integrations, use Full mode:

```bat
Builders\EnCarve-MSYS2\Build\Build.cmd plan --full
Builders\EnCarve-MSYS2\Build\Build.cmd build --full
```

Minimal mode creates and initializes a clean MSYS2 runtime but skips the configured development-package installation and the ITK-specific integrations. Full mode installs the configured package inventory and applies those integrations. Both modes initialize the pacman keyring, perform the required system-update passes, install the EnCarve profile loader, and run their corresponding runtime validation.

The Builder operates in a separate work area and finalizes successful output under `Build-Output\Staging`. Build configuration, package targets, cache behaviour, lifecycle records, validation, and troubleshooting are documented in the Builder guide.

## Historical manual setup

The following numbered steps describe the procedure used before the Builder existed. They are preserved for historical reference and for anyone who needs to understand or reproduce the original manual customization process. They are **not** required when creating a runtime with the current Builder.

The original manual procedure began with installing MSYS2 into the EnCarve-MSYS2 location, then configuring the shell, updating the system, installing packages, and applying the environment-specific fixes described below.

1. **Install MSYS2.** Install it into the designated EnCarve-MSYS2 directory. Complete the initial installation and open the MSYS2 shell before proceeding with the configuration steps below.

2. **Configure the EnCarve profile loader.** Add the following content to `/etc/profile`:

    ```bash
    # ============================================================
    # EnCarve - Load MSYS2 Custom Profile
    # ============================================================
    #
    # Load EnCarve-specific shell configuration from EnCarve-Base.
    #
    # Profile location:
    #   EnCarve-Base/_Toolchains/msys2-profile.sh
    #
    # ENCARVE_BASE is expected to be initialized by the EnCarve
    # launcher before this section executes.
    #
    # The profile can reside in either:
    #   1. A writable EnCarve-Base directory during development.
    #   2. A mounted EnCarve-Base ISO in legacy ISO-based setups.
    #
    # ============================================================

    if [[ -n "$ENCARVE_BASE" ]]; then

        # Convert the resolved Base path to MSYS2 path format.
        encarve_base_path="$(cygpath -u "$ENCARVE_BASE")"

        # Construct the path to the custom MSYS2 profile.
        encarve_profile="$encarve_base_path/_Toolchains/msys2-profile.sh"

        # Load the custom profile if it exists.
        if [[ -f "$encarve_profile" ]]; then

            source "$encarve_profile"

        else

            echo "[EnCarve] WARNING: MSYS2 profile not found:" >&2
            echo "          $encarve_profile" >&2

        fi

        # Clean up temporary variables.
        unset encarve_base_path
        unset encarve_profile

    else

        echo "[EnCarve] WARNING: ENCARVE_BASE is not defined." >&2
        echo "          Custom MSYS2 profile was not loaded." >&2

    fi

    # ============================================================
    # End of EnCarve Custom Profile Loader
    # ============================================================
    ```

3. **Update the MSYS2 system.** Run `pacman -Syu` (repeat 2-3 times, as required by the update process).

4. **Install the required packages.** The following package command records the package selection used by the original manual setup. It is a historical reference, not the authoritative package inventory for current Builder builds. The current package targets are maintained in the Builder configuration.

    ```bash
    pacman -S \
      axel make tree bc bison diffutils dos2unix flex m4 patch sharutils zip unrar \
      mingw-w64-ucrt-x86_64-{vtk,itk,muparser,armadillo,cmake-gui,gcc,gcc-fortran,qt6,\
      cli11,openvr,anari-sdk,boost,seacas,adios2,gl2ps,proj,openslide,eigen3,utf8cpp,\
      exprtk,nlohmann-json,gtest,wxwidgets3.2,git-gui,graphviz,doxygen,ntldd,opencv,\
      upx,octave,codeblocks,toolchain,qt-creator,indent,putty,clang,clang-tools-extra,\
      llvm-openmp,conduit}
    ```

5. **Remove large and unnecessary packages:**

    ```bash
    pacman -R mingw-w64-ucrt-x86_64-qt6-doc
    ```

6. **Clear the pacman cache.** The cache is located in `/var/cache/pacman/pkg/`.

    The original installation directory roughly looked like this (historical installation snapshot, not a guaranteed layout for every MSYS2 installation):

    ```text
    .
    ├── autorebase.bat
    ├── bin
    ├── clang64
    ├── clang64.exe
    ├── clang64.ico
    ├── clang64.ini
    ├── clangarm64
    ├── clangarm64.exe
    ├── clangarm64.ico
    ├── clangarm64.ini
    ├── components.xml
    ├── dev
    ├── etc
    ├── home
    ├── InstallationLog.txt
    ├── installer.dat
    ├── installerResources
    ├── mingw32
    ├── mingw32.exe
    ├── mingw32.ico
    ├── mingw32.ini
    ├── mingw64
    ├── mingw64.exe
    ├── mingw64.ico
    ├── mingw64.ini
    ├── msys2.exe
    ├── msys2.ico
    ├── msys2.ini
    ├── msys2_shell.cmd
    ├── network.xml
    ├── opt
    ├── proc
    ├── tmp
    ├── ucrt64
    ├── ucrt64.exe
    ├── ucrt64.ico
    ├── ucrt64.ini
    ├── usr
    └── var

    16 directories, 27 files
    ```

7. **Apply the ITK/HDF5 patches.** The patches should be applied as described in the [ITK MSYS2 HDF5 patch guide](ITK_MSYS2_HDF5_Patches_README.md). The guide provides one command for each of the three patch targets.

    ```bash
    sed -i \
    's/IMPORTED_LINK_DEPENDENT_LIBRARIES_RELEAS'\
    'E "hdf5_cpp-shared;hdf5-shared;'\
    'hdf5_hl-shared"/IMPORTED_LINK_DEPENDENT_LI'\
    'BRARIES_RELEASE "hdf5_cpp;hdf5;hdf5_hl"/g' \
      /ucrt64/lib/cmake/ITK/ITKTargets-release.cmake
    ```

    And:

    ```bash
    sed -i \
    '/INTERFACE_LINK_LIBRARIES "hdf5_cpp-shared'\
    ';hdf5-shared;hdf5_hl-shared/s/'\
    'hdf5_cpp-shared;hdf5-shared;'\
    'hdf5_hl-shared/hdf5_cpp;hdf5;hdf5_hl/' \
      /ucrt64/lib/cmake/ITK/ITKTargets.cmake
    ```

    And:

    ```bash
    sed -i \
    's/set(ITKHDF5_LIBRARIES "hdf5_cpp-shared;'\
    'hdf5-shared;hdf5_hl-shared")/'\
    'set(ITKHDF5_LIBRARIES "hdf5_cpp;hdf5;'\
    'hdf5_hl")/' \
      /ucrt64/lib/cmake/ITK/Modules/ITKHDF5.cmake
    ```

    These patches are necessary for ITK/VTK-dependent CMake projects to work. The detailed patch guide was originally prepared for ITK `5.4.6-2`; the same three patches were subsequently verified for ITK `5.4.8-1`. The builder checks the installed metadata signatures rather than pinning to either version.

    For builds produced by the **EnCarve-MSYS2 Builder**, the three patches are applied automatically after pacman installs ITK and before the runtime is validated and staged. The patcher checks the installed CMake metadata signatures and expected replacement counts.

    For manual MSYS2 installations, apply the three commands in the detailed patch guide and retain the `.bak` files for rollback.

8. **Correct ITK MINC2 runtime DLL placement.** The MSYS2 UCRT64 ITK package places `libitkminc2.dll` in `/ucrt64/lib/`, while runtime DLLs should be discoverable from `/ucrt64/bin/` (the UCRT64 runtime search path). Copy it with:

    ```bash
    cp -p /ucrt64/lib/libitkminc2.dll /ucrt64/bin/libitkminc2.dll
    ```

    **Keep the original `/ucrt64/lib/libitkminc2.dll` and `/ucrt64/lib/libitkminc2.dll.a`.** The installed ITK CMake imported target can refer to the DLL at its original `lib` location, and the `.dll.a` file is the link-time import library. Do not move or delete either file. The EnCarve-MSYS2 Builder performs and verifies the additional runtime copy automatically.
