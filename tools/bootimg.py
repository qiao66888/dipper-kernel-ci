#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""boot.img（v0/v1/v2）拆包/重打包：内核区 = Image.gz + 原厂追加 DTB"""
import os
import struct
import sys


def rd(p):
    with open(p, "rb") as f:
        return f.read()


def parse(b):
    u = lambda o: struct.unpack("<I", b[o:o + 4])[0]
    return dict(ksize=u(0x08), rsize=u(0x10), ssize=u(0x18), page=u(0x24), hver=u(0x28))


def align(n, p):
    return (n + p - 1) // p * p


def split(path, out):
    b = rd(path)
    h = parse(b)
    p = h["page"]
    os.makedirs(out, exist_ok=True)
    off = p
    k = b[off:off + h["ksize"]]
    off = align(off + h["ksize"], p)
    r = b[off:off + h["rsize"]]
    off = align(off + h["rsize"], p)
    s = b[off:off + h["ssize"]]
    open(os.path.join(out, "header.bin"), "wb").write(b[:p])
    open(os.path.join(out, "kernel.bin"), "wb").write(k)
    open(os.path.join(out, "ramdisk.bin"), "wb").write(r)
    open(os.path.join(out, "second.bin"), "wb").write(s)
    idx = k.find(b"\xd0\x0d\xfe\xed", 100)
    gz, dt = (k, b"") if idx < 0 else (k[:idx], k[idx:])
    open(os.path.join(out, "Image_orig.gz"), "wb").write(gz)
    open(os.path.join(out, "appended_dtb.bin"), "wb").write(dt)
    print("page=%d ramdisk=%d dtb=%d" % (p, len(r), len(dt)))


def pack(boot, outdir, newgz, out):
    orig = rd(boot)
    h = parse(orig)
    p = h["page"]
    hdr = bytearray(orig[:p])
    dtb = rd(os.path.join(outdir, "appended_dtb.bin"))
    kernel = rd(newgz) + dtb
    struct.pack_into("<I", hdr, 0x08, len(kernel))
    buf = bytearray(hdr) + kernel + b"\x00" * (align(len(kernel), p) - len(kernel))
    r = rd(os.path.join(outdir, "ramdisk.bin"))
    buf += r + b"\x00" * (align(len(r), p) - len(r))
    s = rd(os.path.join(outdir, "second.bin"))
    if s:
        buf += s + b"\x00" * (align(len(s), p) - len(s))
    open(out, "wb").write(bytes(buf))
    print("wrote %s (%d bytes) kernel=%d" % (out, len(buf), len(kernel)))


if __name__ == "__main__":
    if sys.argv[1] == "split":
        split(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "pack":
        pack(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
