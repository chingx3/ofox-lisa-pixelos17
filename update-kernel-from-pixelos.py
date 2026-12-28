#!/usr/bin/env python3
"""Extract kernel, dtb, and dtbo from PixelOS lisa Header v3 boot/vendor_boot/dtbo images."""

import argparse
import hashlib
import os
import re
import struct
import sys


def align(size: int, page_size: int) -> int:
    return ((size + page_size - 1) // page_size) * page_size


def write_atomic(path: str, payload: bytes) -> None:
    tmp = f"{path}.tmp.{os.getpid()}"
    try:
        with open(tmp, "wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main() -> int:
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.join(repo_dir, "prebuilts")

    parser = argparse.ArgumentParser(
        description="Extract kernel, dtb, and dtbo from PixelOS lisa images."
    )
    parser.add_argument("--boot", required=True, help="Path to boot.img (Header v3)")
    parser.add_argument("--vendor-boot", required=True, help="Path to vendor_boot.img (Header v3)")
    parser.add_argument("--dtbo", required=True, help="Path to dtbo.img")
    parser.add_argument("--out-dir", default=default_out, help=f"Output dir (default: {default_out})")
    args = parser.parse_args()

    for p in (args.boot, args.vendor_boot, args.dtbo):
        if not os.path.isfile(p):
            print(f"Error: file not found: {p}", file=sys.stderr)
            return 1

    # 1. boot.img (Header v3) -> uncompressed ARM64 Image
    with open(args.boot, "rb") as f:
        boot = f.read()
    if len(boot) < 4096 or boot[:8] != b"ANDROID!":
        print("Error: boot image missing ANDROID! magic", file=sys.stderr)
        return 1
    k_size, _r_size, _os_ver, hdr_size = struct.unpack_from("<4I", boot, 8)
    hdr_ver = struct.unpack_from("<I", boot, 40)[0]
    if hdr_ver != 3 or hdr_size != 1580 or k_size == 0:
        print(f"Error: unexpected boot header v{hdr_ver} hdr_size={hdr_size} k_size={k_size}", file=sys.stderr)
        return 1
    if 4096 + k_size > len(boot):
        print("Error: kernel exceeds boot.img size", file=sys.stderr)
        return 1
    kernel = boot[4096 : 4096 + k_size]
    m = re.search(rb"Linux version [^\x00\n]{10,160}", kernel)
    kernel_ver = m.group(0).decode("utf-8", "replace") if m else "unknown"

    # 2. vendor_boot.img (Header v3) -> dtb.img
    with open(args.vendor_boot, "rb") as f:
        vb = f.read()
    if len(vb) < 4096 or vb[:8] != b"VNDRBOOT":
        print("Error: vendor_boot image missing VNDRBOOT magic", file=sys.stderr)
        return 1
    vhdr_ver, vpg, _vkaddr, _vraddr, vramdisk_sz = struct.unpack_from("<5I", vb, 8)
    vhdr_sz, vdtb_sz, _vdtb_addr = struct.unpack_from("<IIQ", vb, 2096)
    if vhdr_ver != 3 or vpg != 4096 or vdtb_sz == 0:
        print(f"Error: unexpected vendor_boot header v{vhdr_ver} page={vpg} dtb={vdtb_sz}", file=sys.stderr)
        return 1
    vdtb_off = align(vhdr_sz, vpg) + align(vramdisk_sz, vpg)
    if vdtb_off + vdtb_sz > len(vb):
        print("Error: dtb exceeds vendor_boot.img size", file=sys.stderr)
        return 1
    dtb = vb[vdtb_off : vdtb_off + vdtb_sz]
    if dtb[:4] != b"\xd0\x0d\xfe\xed":
        print(f"Error: invalid dtb magic {dtb[:4].hex()}", file=sys.stderr)
        return 1

    # 3. dtbo.img -> trim trailing AVB/padding to dtbo total_size
    with open(args.dtbo, "rb") as f:
        dtbo_raw = f.read()
    if len(dtbo_raw) < 32 or dtbo_raw[:4] != b"\xd7\xb7\xab\x1e":
        print(f"Error: invalid dtbo magic {dtbo_raw[:4].hex()}", file=sys.stderr)
        return 1
    dtbo_total = struct.unpack_from(">I", dtbo_raw, 4)[0]
    if dtbo_total == 0 or dtbo_total > len(dtbo_raw):
        print(f"Error: invalid dtbo total_size={dtbo_total} (file={len(dtbo_raw)})", file=sys.stderr)
        return 1
    dtbo = dtbo_raw[:dtbo_total]

    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(os.path.join(out_dir, "dtb"), exist_ok=True)
    outputs = [
        ("Image", kernel),
        (os.path.join("dtb", "lisa.dtb"), dtb),
        ("dtbo.img", dtbo),
    ]
    for name, payload in outputs:
        dst = os.path.join(out_dir, name)
        write_atomic(dst, payload)
        print(f"Wrote {dst} ({len(payload)} bytes, sha256={hashlib.sha256(payload).hexdigest()})")
    print(f"Kernel: {kernel_ver}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
