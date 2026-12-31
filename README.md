# OrangeFox Recovery R12.0 for Xiaomi 11 Lite 5G NE (lisa) - PixelOS 17

Device tree for building OrangeFox Recovery **R12.0** (`fox_16.0`) tailored for **PixelOS 17** on `lisa` (SM7325 / `lahaina`), adapted from [Termuxtest1-Lisa/twrp_device_xiaomi_lisa](https://github.com/Termuxtest1-Lisa/twrp_device_xiaomi_lisa) (`fox-12.1`).

## PixelOS 17 Customizations

- **Kernel / DTB / DTBO**: Extracted from PixelOS 17.2 (`5.4.302-qgki-g3f41818b972c`, `2026-12-29`, security patch `2026-12-05`) into `prebuilts/` (`Image`, `dtb/lisa.dtb`, `dtbo.img`), matching all 11 vendor kernel modules in `TW_LOAD_VENDOR_MODULES`.
- **Partition Layout (Virtual A/B, Header v3, `vendor_boot`)**: Configured with `BOARD_MOVE_RECOVERY_RESOURCES_TO_VENDOR_BOOT := true`, `BOARD_BOOT_HEADER_VERSION := 3`, `BOARD_INCLUDE_DTB_IN_BOOTIMG := true`, `BOARD_DTBOIMG_PARTITION_SIZE := 25165824`, and `TARGET_USERIMAGES_USE_EXT4 := true` + `F2FS` (all 6 dynamic partitions are `ext4` on PixelOS 17: `system`, `system_ext`, `product`, `vendor`, `vendor_dlkm`, `odm`).
- **Decryption & Format Data**: Uses Keymaster 4.1 (`wrappedkey_v0`, FBE v2, metadata encryption, `f2fs` + `inlinecrypt`), `OF_USE_DMCTL := 1`, vendor libraries isolated under `vendor/lib64/` (avoiding `system/lib64/libc++.so` conflicts), and removes `/data` from `recovery/root/system/etc/twrp.flags` so `recovery.fstab` is the single source of truth.
- **fox_16.0 Compatibility**: Sets `PLATFORM_VERSION := 99.87.36`, adds Android 16/17 `logd` control socket + `task_profiles.json`, adds SDK 36/37 to VINTF `system-sdk`, clones `LineageOS/android_hardware_qcom_bootctrl` (`lineage-23.2-caf`) in CI, removes `-Werror` from `gpt-utils`, removes obsolete `FOX_USE_NANO_EDITOR`, and removes the looping `set-flash.sh` script.
- **About Screen Build Card**: Uses `patch-about-card.py` via `BOARD_RECOVERY_IMAGE_PREPARE` to add Card 5 (`ischingx3` / `Build for PixelOS 17` / `with Gemini 4`) and move the `More` button to the bottom card while preserving the upstream maintainer card (`Termux`).

## Verified on Hardware (Build #7 + Local Repack)

- Boots straight into OrangeFox Recovery on PixelOS 17.2 (`vendor_boot_b`, kernel `5.4.302-qgki-g3f41818b972c`) with SELinux `Enforcing` and all 11 matching `.ko` kernel modules loaded.
- Decrypts Android 17 PixelOS `/data` (`f2fs`, `inlinecrypt`, `wrappedkey_v0`, metadata encryption, Keymaster 4.1) cleanly.
- Normal PixelOS 17.2 OS boot works cleanly with stock `first_stage_ramdisk/` (including `modprobe`) and clean `vendor_cmdline` (no `androidboot.selinux=permissive`).
- PixelOS 17 AIDL vibrator HAL (`vendor.qti.hardware.vibrator.service`, VINTF XML, 8 vendor libs including `libexpat.so`, and `aw8624_haptic`) works physically in OrangeFox Recovery under SELinux `Enforcing` with zero touch lag.
- `android.hardware.boot@1.2::IBootControl` (`bootctl`) and full Virtual A/B ADB Sideload OTA flashing (PixelOS 17 OTA ZIP to inactive slot and reboot into OS) work end-to-end.
- Magisk `v31.1` label is present in the ramdisk.

## Applied in Source (Not Yet Rebuilt or Tested in CI)

The following permanent fixes are committed on `fox_16.0` for the next build (Build #8 has not been run yet):

- Bundled PixelOS 17's complete AIDL vibrator HAL (`vendor.qti.hardware.vibrator.service`, `vendor.qti.hardware.vibrator.service.xml`, 8 `.so` libs including `libexpat.so`, and `aw8624_haptic.bin`) with `TW_SUPPORT_INPUT_AIDL_HAPTICS := true` and `TW_SUPPORT_INPUT_AIDL_HAPTICS_FIX_OFF := true`.
- Added `TW_USE_LEGACY_BATTERY_SERVICES := true` in `BoardConfig.mk` to stop 1-second `android.hardware.health.IHealth/default` log spam (not yet tested in recovery).
- Bundled stock PixelOS 17.2 `first_stage_ramdisk/` regular files (20 files, including `system/bin/modprobe`) and `lib/modules/` (`11` `.ko` modules + `modules.*`) in `recovery/root/`, with `BOARD_RECOVERY_IMAGE_PREPARE` setting `0755` permissions and creating the 5 Windows-safe symlinks (`defrag.f2fs`, `dump.f2fs`, `resize.f2fs`, `linker_asan64`, `linker_hwasan64`).
- Removed `BOARD_KERNEL_CMDLINE += androidboot.selinux=permissive` from `BoardConfig.mk`.
- Added `vendor/etc/vintf/manifest/android.hardware.boot@1.2.xml` and `start boot-hal-1-2` in `init.recovery.qcom.rc` so `update_engine_sideload` and `bootctl` can access `android.hardware.boot@1.2::IBootControl/default`.
- Added CI verification checks in `.github/workflows/build-orangefox.yml` for `first_stage_ramdisk/fstab.default`, `lib/modules/modules.load`, `vendor/etc/vintf/manifest/android.hardware.boot@1.2.xml`, absence of `androidboot.selinux=permissive` in `vendor_cmdline`, and presence of the PixelOS 17 vibrator HAL files.

## Not Yet Tested on Device

- Fresh CI build from the updated source tree (Build #8).
- Format Data flow (`dmctl` metadata removal + `make_f2fs` + reboot back to OS).
- Backup and Restore of partitions and `/data`.

## Build via GitHub Actions

1. Open the **Actions** tab.
2. Select **Build OrangeFox R12.0 (lisa - PixelOS 17)**.
3. Click **Run workflow** (optionally set `fox_variant`, `maintainer`, `publish_release`, `build_jobs`, `sync_jobs`, and `allow_bundled_magisk`).
4. Download the `.img`, `.zip`, `BUILD_INFO.txt`, and `SHA256SUMS.txt` from the workflow artifacts.

## Updating Prebuilts from Future PixelOS Releases

```bash
python update-kernel-from-pixelos.py --boot boot.img --vendor-boot vendor_boot.img --dtbo dtbo.img
```

## Credits

- PixelOS 17 `fox_16.0` adaptation and GitHub Actions workflow: By Gemini 4
- Upstream `fox-12.1` device tree: [Termuxtest1-Lisa/twrp_device_xiaomi_lisa](https://github.com/Termuxtest1-Lisa/twrp_device_xiaomi_lisa) (`Termux`)
- Prebuilt kernel, DTB, and DTBO: PixelOS `lisa` maintainers
- OrangeFox Recovery Project (`fox_16.0`) and TeamWin Recovery Project (TWRP)
