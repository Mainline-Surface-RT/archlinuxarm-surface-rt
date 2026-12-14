# Build

Use an ARMv7 Arch Linux ARM installation with the development tools for the selected package. The submodules pin the kernel and Mesa versions used by these recipes.

## Kernel

Place `sd8797_uapsta.bin` and the Surface RT `sd8797_btuart.bin` in `firmware/mrvl/`. The SDIO firmware for Bluetooth is board-specific. The firmware directory can also be supplied with `SURFACE_RT_FIRMWARE_DIR`.

The kernel helper uses Clang, LLD, and the ARM hard-float cross toolchain.

```sh
JOBS=4 tools/build_kernel.sh
```

On ARMv7, set `CROSS_COMPILE=` to use the native target. The kernel image and DTBs are under `build/kernel/arch/arm/boot/`. The 2 GiB EFI DTB is `dts/nvidia/tegra30-microsoft-surface-rt-efi-2gb.dtb`. The 1 GiB EFI DTB is a fallback.

Build the Arch package with `CROSS_COMPILE= makepkg -s` in `packages/linux-surface-rt`. Install the package and select its kernel and DTB in your existing EFI boot entry.

## Mesa Grate

Install the development dependencies for Mesa, Meson, Ninja, and pkgconf. Build with `makepkg` in `packages/mesa-grate-surface-rt`. The package replaces the stock Mesa package.

To cross-compile on another architecture, prepare an Arch Linux ARM sysroot with the Mesa development dependencies and target GCC libraries. Run `SURFACE_RT_SYSROOT=/path/to/rootfs tools/configure_mesa_arm.py`, followed by `ninja -C build/mesa-arm`.

## Audio, Bluetooth, and video decode

Build `packages/surface-rt-audio` with `makepkg` for ALSA UCM profiles. Install `configs/surface-rt-bluetooth.service` into `/etc/systemd/system/` and enable it. The boot entry for Bluetooth must include `mwifiex_sdio.firmware_name=mrvl/sd8797_btuart.bin`.

Build `packages/libva-tegra-vde` with `makepkg` for VA-API access to the kernel's H.264 VDE driver. Set `LIBVA_DRIVER_NAME=tegra` when testing the driver with `vainfo` or FFmpeg.

## Cameras

The kernel exposes the front and rear OV9726 sensors through V4L2. Apply [the Tegra VI patch](patches/libcamera/0001-simple-support-tegra-video.patch) to libcamera 0.7.2 and build its simple pipeline with the software ISP. Install the matching PipeWire libcamera plugin for desktop camera access. The sensors share a bus and stream one at a time.

Both cameras were tested at 30 FPS through PipeWire. GNOME Snapshot can switch between the sensors. Its 720p preview still stutters on the current Cairo rendering path.
