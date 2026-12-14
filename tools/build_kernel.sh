#!/usr/bin/env bash
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source_dir="$project/sources/kernel"
build_dir="$project/build/kernel"
firmware_dir=${SURFACE_RT_FIRMWARE_DIR:-"$project/firmware"}
cross_compile=${CROSS_COMPILE-arm-linux-gnueabihf-}
firmware=(mrvl/sd8797_uapsta.bin mrvl/sd8797_btuart.bin)
if [[ ! -f "$source_dir/Makefile" ]]; then
    printf 'Initialize the kernel submodule with git submodule update --init sources/kernel\n' >&2
    exit 1
fi
for image in "${firmware[@]}"; do
    if [[ ! -f "$firmware_dir/$image" ]]; then
        printf 'Missing firmware file %s/%s\n' "$firmware_dir" "$image" >&2
        exit 1
    fi
done
mkdir -p "$build_dir"
if [[ ! -f "$build_dir/.config" ]]; then
    cp "$project/configs/surface-rt.config" "$build_dir/.config"
fi
"$source_dir/scripts/config" --file "$build_dir/.config" \
    --set-str EXTRA_FIRMWARE_DIR "$(realpath "$firmware_dir")" \
    --set-str EXTRA_FIRMWARE "${firmware[*]}"
make -C "$source_dir" O="$build_dir" ARCH=arm LLVM=1 LLVM_IAS=1 LOCALVERSION= \
  CROSS_COMPILE="$cross_compile" olddefconfig
make -C "$source_dir" O="$build_dir" ARCH=arm LLVM=1 LLVM_IAS=1 LOCALVERSION= \
  CROSS_COMPILE="$cross_compile" -j"${JOBS:-2}" \
  zImage nvidia/tegra30-microsoft-surface-rt.dtb \
  nvidia/tegra30-microsoft-surface-rt-efi.dtb \
  nvidia/tegra30-microsoft-surface-rt-efi-2gb.dtb modules
