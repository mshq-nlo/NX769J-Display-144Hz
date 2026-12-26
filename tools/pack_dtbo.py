#!/usr/bin/env python3
"""Repack an NX769J DTBO image from a stock dump + replacement DTBs.

The ZTE/NX769J DTBO header and entries are big-endian on disk
(DT_TABLE_MAGIC 0xd7b7ab1e). All non-replaced overlay entries are copied
byte-for-byte from the stock image; offsets are recomputed contiguously from
the original first-entry offset and the result is zero-padded to --pad bytes.

Usage:
  pack_dtbo.py --stock stock_dtbo_b.img \
               --replace 15=dtbo_15.dtb --replace 16=dtbo_16.dtb \
               --out dtbo_b_patched.img [--pad 25165824]
"""
import argparse
import hashlib
import pathlib
import struct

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
        entries.append({'size': size, 'offset': doff, 'id': did, 'rev': rev,
                        'custom': custom, 'blob': data[doff:doff + size]})
    return {'magic': magic, 'total_size': total_size, 'header_size': header_size,
            'entry_size': entry_size, 'count': count, 'entries_off': entries_off,
            'page_size': page_size, 'version': version, 'entries': entries}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stock', required=True, help='stock dtbo_b dump (24 MiB)')
    ap.add_argument('--replace', action='append', default=[], metavar='IDX=DTB',
                    help='replace overlay entry IDX (decimal) with DTB file; repeatable')
    ap.add_argument('--out', required=True)
    ap.add_argument('--pad', type=int, default=25165824, help='final partition image size in bytes (default 24 MiB)')
    args = ap.parse_args()

    stock_data = pathlib.Path(args.stock).read_bytes()
    h = split(stock_data)
    repl = {}
    for item in args.replace:
        idx_s, path = item.split('=', 1)
        idx = int(idx_s)
        blob = pathlib.Path(path).read_bytes()
        repl[idx] = blob
        print(f'replace entry {idx}: {path} ({len(blob)} bytes, sha256 {hashlib.sha256(blob).hexdigest()})')

    entries = h['entries']
    blobs = []
    for i, e in enumerate(entries):
        blobs.append(repl.get(i, e['blob']))

    header = bytearray(struct.pack('>8I', h['magic'], 0, h['header_size'], h['entry_size'],
                                   h['count'], h['entries_off'], h['page_size'], h['version']))
    cur = entries[0]['offset']
    ents = bytearray()
    for e, blob in zip(entries, blobs):
        ents += struct.pack('>4I', len(blob), cur, e['id'], e['rev'])
        ents += struct.pack('>4I', *e['custom'])
        cur += len(blob)
    struct.pack_into('>I', header, 4, cur)
    out = bytearray(header) + ents
    if len(out) != entries[0]['offset']:
        raise SystemExit(f'header+entries size mismatch: {len(out)} != {entries[0]["offset"]}')
    for blob in blobs:
        out += blob
    if len(out) != cur:
        raise SystemExit(f'total size mismatch: {len(out)} != {cur}')
    if len(out) > args.pad:
        raise SystemExit(f'DTBO image {len(out)} exceeds pad size {args.pad}')
    out += b'\x00' * (args.pad - len(out))
    pathlib.Path(args.out).write_bytes(bytes(out))
    print(f'wrote {args.out}: size={len(out)} dtbo_total={cur} sha256={hashlib.sha256(out).hexdigest()}')


if __name__ == '__main__':
    main()
