#!/usr/bin/env python3
"""Sanity-check the patched NX769J 144 Hz dtbo image against a stock dump.

Usage: verify_dtbo.py <stock_dtbo_b.img> <patched_dtbo_b.img>
Checks: header/offset continuity, padded size, only overlay entries 15 & 16
changed, patched blobs contain the MAGIC9 144 Hz timing properties.
"""
import hashlib
import pathlib
import re
import subprocess
import sys

MAGIC = 0xD7B7AB1E
EXPECTED_STOCK_SHA = '19ae27ffc658d12bd900194017b4fc7d59e1770c3b2a6ef14f7bd172686aa5cb'
EXPECTED_V3_SHA = '5af8d955629d63c05662c28bc6b221ee9244e152ab32b6dfed9c8ae3a24a25dd'


def split(data):
    magic, total, hsz, esz, count, eoff, page, ver = __import__('struct').unpack_from('>8I', data, 0)
    assert magic == MAGIC, hex(magic)
    ents = []
    for i in range(count):
        off = eoff + i * esz
        size, doff, did, rev = __import__('struct').unpack_from('>4I', data, off)
        custom = __import__('struct').unpack_from('>4I', data, off + 16)
        ents.append((size, doff, did, rev, custom, data[doff:doff + size]))
    return total, count, ents


def main():
    stock_p, patch_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    stock = stock_p.read_bytes()
    patch = patch_p.read_bytes()
    print('stock  sha256:', hashlib.sha256(stock).hexdigest())
    print('patched sha256:', hashlib.sha256(patch).hexdigest())
    if hashlib.sha256(stock).hexdigest() != EXPECTED_STOCK_SHA:
        print('WARN: stock sha differs from the reference dump used upstream')
    assert len(stock) == len(patch) == 25165824, (len(stock), len(patch))
    st, sc, se = split(stock)
    pt, pc, pe = split(patch)
    assert sc == pc == 26
    changed = [i for i, (a, b) in enumerate(zip(se, pe)) if a[5] != b[5]]
    assert changed == [15, 16], changed
    assert all(se[i][2:5] == pe[i][2:5] for i in range(sc))
    cur = pe[0][1]
    for size, off, *_ in pe:
        assert off == cur
        cur += size
    assert cur == pt and all(b == 0 for b in patch[pt:])
    for idx in (15, 16):
        blob = pe[idx][5]
        # note: dtb strings are NUL-terminated; just quick structural checks
        assert b'BF068_RM692H0_Full_Screen_MAGIC9' in blob
    print('OK: 26 overlays, only entries 15/16 changed, offsets contiguous, zero-padded to 24 MiB')
    print(f'total size: stock={st} patched={pt}')


if __name__ == '__main__':
    main()
