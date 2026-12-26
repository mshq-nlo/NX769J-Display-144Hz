#!/usr/bin/env python3
"""Split an NX769J (ZTE) DTBO partition image into individual overlay DTBs.

Note: this platform's DTBO table header/entries are big-endian on disk
(unlike the usual little-endian AOSP dt_table_header). Detected/validated
by DT_TABLE_MAGIC = 0xd7b7ab1e.

Usage: split_dtbo.py <dtbo.img> <out_dir>
"""
import pathlib
import struct
import sys

MAGIC = 0xD7B7AB1E


def split(data: bytes):
    magic, total_size, header_size, entry_size, count, entries_off, page_size, version = struct.unpack_from('>8I', data, 0)
    if magic != MAGIC:
        raise SystemExit(f'bad DTBO magic: {magic:#x}')
    entries = []
    for i in range(count):
        off = entries_off + i * entry_size
        size, doff, did, rev = struct.unpack_from('>4I', data, off)
        custom = struct.unpack_from('>4I', data, off + 16)
        entries.append({'index': i, 'size': size, 'offset': doff, 'id': did, 'rev': rev,
                        'custom': custom, 'blob': data[doff:doff + size]})
    return {'magic': magic, 'total_size': total_size, 'header_size': header_size,
            'entry_size': entry_size, 'count': count, 'entries_off': entries_off,
            'page_size': page_size, 'version': version, 'entries': entries}


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    img = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    h = split(img.read_bytes())
    out.mkdir(parents=True, exist_ok=True)
    for e in h['entries']:
        (out / f"dtbo_{e['index']:02d}.dtb").write_bytes(e['blob'])
    print(f"magic={h['magic']:#x} total={h['total_size']} entries={h['count']} page={h['page_size']} version={h['version']}")
    print(f"wrote {h['count']} DTBs to {out}")


if __name__ == '__main__':
    main()
