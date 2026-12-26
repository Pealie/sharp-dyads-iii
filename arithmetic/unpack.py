"""Decode the three archived Lean files to plain text without executing Lean."""
import argparse
import hashlib
import lzma
import re
from pathlib import Path

# SHA-256 of the raw UTF-8 source bytes, as stored by Git.
DIGEST = {
    "III": "8a2b9ebf44b4491e40a243f2f33a292bb332a29c4a5dec97f2c32c0c2a6285da",
    "II": "c40eb079dd37764129ec8257e1610553fa2f705cda9f094eac16bc10a0bbd73e",
    "NovaraX": "fa1bf65bd795924357d457de8bfefa37f4759e597e1008d4d3b9dbed8976a26f",
}


def checksum(data):
    h = 2166136261
    for c in data:
        h = ((h ^ c) * 16777619) & 0xffffffff
    return h


def packet(src, kind, width, size):
    header = r'^#board_' + kind + r' (\d+) (\d+)\n((?:"[^"]*"\n)+)'
    length, expected, literals = re.search(header, src, re.M).groups()
    s = ''.join(re.findall(r'"([^"]*)"', literals)).encode('ascii')
    data = bytearray()
    if len(s) % width:
        raise ValueError("Truncated base-93 data")
    for start in range(0, len(s), width):
        v = 0
        for c in s[start:start + width]:
            v = 93*v + c - 32 - (c > 34) - (c > 92)
        data.extend(v.to_bytes(size, 'little'))
    if kind == 'bits':
        b = data[:int(length)]
    else:
        spec = dict(id=lzma.FILTER_LZMA1, lc=4, lp=0, pb=0, dict_size=1 << 24)
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[spec])
        b = decoder.decompress(data, max_length=int(length))
    if len(b) != int(length) or checksum(b) != int(expected):
        raise ValueError('Bad ' + kind + ' packet')
    return b


def chunks(b):
    """Expand the fixed vocabulary and numbered constant references."""
    words = []
    pos = 0
    for _ in range(668):
        n = b[pos]
        words.append(b[pos + 1:pos + n + 1])
        pos += n + 1
    out = bytearray()
    while pos < len(b):
        v = b[pos]
        pos += 1
        if 32 <= v < 127 or v in (10, 30):
            out.append(v)
        elif v == 255:
            out.append(b[pos])
            pos += 1
        else:
            i = v - 97 if v >= 127 else v - (v > 10) - (v > 30)
            if v >= 253:
                i = 156 + (v - 253)*256 + b[pos]
                pos += 1
            out.extend(words[i])
    return [re.sub('§([0-9]+)§', r'BoardSource.data\1', s).encode('utf-8')
            for s in out.decode('utf-8').split(chr(30))]


def read_bytes(path, label):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST[label]:
        raise ValueError(f"Expected the archived {label} source with LF line endings")
    src = raw.decode('utf-8')
    width, size = (115, 94) if label == "III" else (16, 13)
    bits, tables, text = [packet(src, kind, width, size)
                          for kind in ('bits', 'tables', 'text')]
    parts = chunks(text)
    checks = re.findall(r'^#board_run (\d+) (\d+) (\d+)', src, re.M)
    expected = 33 if label == "III" else 32
    if len(parts) != expected or len(checks) != expected:
        raise ValueError("Unexpected number of source chunks")
    for i, (idx, n, h) in enumerate(checks):
        data = parts[i]
        if int(idx) != i or len(data) != int(n) or checksum(data) != int(h):
            raise ValueError(f'Bad chunk {i}')
    return src, bits, tables, parts


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('directory', type=Path, help='a new directory for the text files')
    cli.add_argument('--label', choices=list(DIGEST), default='III')
    args = cli.parse_args()
    _, _, _, parts = read_bytes(args.source, args.label)
    args.directory.mkdir()
    for i, data in enumerate(parts):
        (args.directory / f'chunk{i:02d}.txt').write_bytes(data)
    print('Packets and chunks checked:', len(parts), 'chunks,',
          sum(map(len, parts)), 'source bytes')


if __name__ == '__main__':
    main()
