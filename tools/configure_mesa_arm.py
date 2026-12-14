#!/usr/bin/env python3
"""Configure an ARMv7 hard-float Mesa build against the prepared Arch rootfs."""
from pathlib import Path
import subprocess
import argparse
import os
import platform

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--wipe', action='store_true')
args = parser.parse_args()

project = Path(__file__).resolve().parents[1]
if not (project / "sources/mesa/meson.build").is_file():
    raise SystemExit("Initialize the Mesa submodule with git submodule update --init sources/mesa")

cross_args = []
if not platform.machine().startswith("armv7") or "SURFACE_RT_SYSROOT" in os.environ:
    rootfs = Path(os.environ.get("SURFACE_RT_SYSROOT", project / "rootfs")).resolve()
    gcc_dirs = list((rootfs / "usr/lib/gcc").glob("*/*/crtbeginS.o"))
    if len(gcc_dirs) != 1:
        raise SystemExit(f"Expected one target GCC installation, found {gcc_dirs}")
    gcc_dir = gcc_dirs[0].parent
    common = ["--target=armv7l-unknown-linux-gnueabihf", f"--sysroot={rootfs}",
              f"--gcc-install-dir={gcc_dir}"]
    cross = project / "build/armv7h-arch.ini"
    cross.parent.mkdir(parents=True, exist_ok=True)
    cross.write_text(
        "[binaries]\n"
        f"c = {['clang', *common]!r}\n"
        f"cpp = {['clang++', *common]!r}\n"
        "c_ld = 'lld'\ncpp_ld = 'lld'\n"
        "ar = 'llvm-ar'\nstrip = 'llvm-strip'\npkg-config = 'pkg-config'\n"
        "[host_machine]\nsystem = 'linux'\ncpu_family = 'arm'\n"
        "cpu = 'cortex-a9'\nendian = 'little'\n"
        "[properties]\nneeds_exe_wrapper = true\n"
        f"sys_root = '{rootfs}'\n"
        f"pkg_config_libdir = {list(map(str, [rootfs/'usr/lib/pkgconfig', rootfs/'usr/share/pkgconfig']))!r}\n"
        "[built-in options]\n"
        "c_args = ['-mcpu=cortex-a9', '-mfpu=neon-vfpv3', '-mfloat-abi=hard']\n"
        "cpp_args = ['-mcpu=cortex-a9', '-mfpu=neon-vfpv3', '-mfloat-abi=hard']\n"
    )
    cross_args = ["--cross-file", str(cross)]

subprocess.run([
    "meson", "setup", *(['--wipe'] if args.wipe else []),
    str(project / "build/mesa-arm"), str(project / "sources/mesa"),
    *cross_args, "--prefix=/usr", "--libdir=lib", "--buildtype=release",
    "--wrap-mode=nodownload", "-Dplatforms=x11,wayland", "-Dgallium-drivers=grate,softpipe",
    "-Dvulkan-drivers=[]", "-Dllvm=disabled", "-Dgallium-va=disabled",
    "-Dgallium-rusticl=false", "-Dvideo-codecs=[]", "-Degl=enabled", "-Dgbm=enabled",
    "-Dgles1=enabled", "-Dgles2=enabled", "-Dglx=dri", "-Dglvnd=enabled",
    "-Dbuild-tests=false", "-Dtools=[]",
], check=True)
