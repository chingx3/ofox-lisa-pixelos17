# OrangeFox Recovery R12.0 for Xiaomi 11 Lite 5G NE (lisa) - PixelOS 17

Device tree for building OrangeFox Recovery **R12.0** (`fox_16.0`) tailored for **PixelOS 17** on `lisa` (SM7325 / `lahaina`), adapted from [Termuxtest1-Lisa/twrp_device_xiaomi_lisa](https://github.com/Termuxtest1-Lisa/twrp_device_xiaomi_lisa) (`fox-12.1`).

## PixelOS 17 Customizations

- **Kernel / DTB / DTBO**: Extracted from PixelOS 17 (`5.4.302-qgki-g1d6264945524`, `2026-12-09`) into `prebuilts/` (`Image`, `dtb.img`, `dtbo.img`), matching all 11 vendor kernel modules in `TW_LOAD_VENDOR_MODULES`.
- **Partition Layout (Virtual A/B, Header v3, `vendor_boot`)**: Configured with `BOARD_MOVE_RECOVERY_RESOURCES_TO_VENDOR_BOOT := true`, `BOARD_BOOT_HEADER_VERSION := 3`, `BOARD_INCLUDE_DTB_IN_BOOTIMG := true`, `BOARD_DTBOIMG_PARTITION_SIZE := 25165824`, and `TARGET_USERIMAGES_USE_EXT4 := true` + `F2FS` (all 6 dynamic partitions are `ext4` on PixelOS 17: `system`, `system_ext`, `product`, `vendor`, `vendor_dlkm`, `odm`).
- **Decryption & Format Data**: Uses Keymaster 4.1 (`wrappedkey_v0`, FBE v2, metadata encryption, `f2fs` + `inlinecrypt`), `OF_USE_DMCTL := 1`, vendor libraries isolated under `vendor/lib64/` (avoiding `system/lib64/libc++.so` conflicts), and removes `/data` from `recovery/root/system/etc/twrp.flags` so `recovery.fstab` is the single source of truth.
- **fox_16.0 Compatibility**: Sets `PLATFORM_VERSION := 99.87.36`, adds Android 16/17 `logd` control socket + `task_profiles.json`, adds SDK 36/37 to VINTF `system-sdk`, clones `LineageOS/android_hardware_qcom_bootctrl` (`lineage-23.2-caf`) in CI, removes `-Werror` from `gpt-utils`, removes obsolete `FOX_USE_NANO_EDITOR`, and removes the looping `set-flash.sh` script.
- **About Screen Build Card**: Uses `patch-about-card.py` via `BOARD_RECOVERY_IMAGE_PREPARE` to add Card 5 (`ambnk` / `Build for PixelOS 17` / `with Gemini 4`) and move the `More` button to the bottom card while preserving the upstream maintainer card (`Termux`).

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
