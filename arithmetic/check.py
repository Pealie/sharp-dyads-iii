"""Recalculate the three finite certificate values P + A - E using exact arithmetic."""
import argparse
import json
import re
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

from unpack import read_bytes


def require(condition, message='Unexpected table layout'):
    if not condition:
        raise ValueError(message)


def extract(path, label):
    """Read the projection inputs from the packed proof and its Lean declarations."""
    src, bits, packed, chunks = read_bytes(path, label)
    inp = iter(packed)

    def u():
        # Unsigned base-128 integer, low digits first, continuation in bit 7.
        shift = x = 0
        for c in inp:
            x |= (c & 127) << shift
            if c < 128:
                return x
            shift += 7
        raise EOFError

    def z():
        v = u()
        return v // 2 if v % 2 == 0 else -1 - v // 2

    def seq():
        return tuple(u() for _ in range(u()))

    def skip(n):
        for _ in range(n):
            u()

    def scaled():
        return z() << u()

    # Build the 181 changes of basis in the 191 raw coordinates. For a
    # product, a monomial is represented by the sorted tuple of its letters.
    m, n, qo, _ = u(), u(), u(), u()
    require((m, n) == (191, 181))
    skip(m * (m + 1))  # upper triangle of the signed moment table
    ef, nl = u(), u()

    def transform(key):
        v, p = z(), u()
        require(ef >= p or v == 0)
        return key, v << max(0, ef - p)

    fac = []
    for i in range(nl):
        fac.append([transform(())] + [transform((j,)) for j in range(i + 1)])
    for j in range(u()):
        fac.append([transform((j + nl,))])
    require(u() == 0)
    skip(2)
    seq()
    seq()
    words = {seq(): idx for idx in range(m)}
    require(len(words) == m)
    rows = []
    for _ in range(n):
        fs = seq()
        skip(2)
        if u() == 0:
            cur = {(): 1}
            for f in fs:
                nxt = {}
                for w, c in cur.items():
                    for w2, c2 in fac[f]:
                        k = tuple(sorted(w + w2))
                        nxt[k] = nxt.get(k, 0) + c*c2
                cur = {w: c for w, c in nxt.items() if c}
            row = {words[w]: c for w, c in cur.items()}
            den = 1 << (len(fs) * ef)
        else:
            den = u() << u()
            row = {u(): scaled() for _ in range(u())}
        rows.append((row, den))

    # Factor bits are little-endian. The high bit stores the sign and the
    # leading bit of the magnitude is implicit. Factor 549 maps to data554.
    shift, _, fmode, nf = u(), u(), u(), u()
    require(fmode == 1)
    dims = [(u(), u()) for _ in range(nf)]
    bitpos = 0
    factors = []
    for width, count in dims:
        vals = []
        for _ in range(count):
            bl = u()
            require(bl <= 34)
            if bl:
                start = bitpos // 8
                window = int.from_bytes(bits[start:start + 6], 'little')
                p = (window >> (bitpos % 8)) & ((1 << bl) - 1)
                bitpos += bl
                sign = 1 << (bl - 1)
                v = (p & (sign - 1)) | sign
                vals.append((-v if p & sign else v) << shift)
            else:
                vals.append(0)
        factors.append(vals + [0] * (width - count))
    require((bitpos + 7) // 8 == len(bits))
    y = factors[549:549 + n]
    require(len(y) == n and all(len(row) == 77 for row in y))

    # Skip block and split descriptors before the mixed moments.
    for _ in range(u()):
        skip(2)
        for _ in range(u()):
            for _ in range(u()):
                u()
                seq()
                seq()
            skip(2 * u())
    for _ in range(u()):
        seq()
        seq()
        skip(4)
    ntaps, ql, ld = u(), u(), u()
    require(ntaps == 24)
    ln = []
    for _ in range(ntaps):
        raw = [scaled() for j in range(m)]
        row_ln = []
        for row, den in rows:
            val, rem = divmod(ql * sum(raw[j] * v for j, v in row.items()), den * ld)
            require(rem == 0, 'Inexact scaled mixed moment')
            row_ln.append(val)
        ln.append(row_ln)

    # Skip norm tables, then in III extend only the first class for P.
    for _ in range(u()):
        seq()
        seq()
        skip(2)
    mode, count = u(), u()
    require(mode in (0, 1))
    if mode == 0:
        u()
    for _ in range(count):
        seq()
        kind = u()
        skip(4 if mode == 1 or kind != 2 else 2)
    if label == 'III':
        for i, width in enumerate((79, 129, 122)):
            require(u() == width)
            for row in y:
                vec = [z() * 16 for _ in range(u())]
                require(len(vec) <= width)
                if i == 0:
                    row.extend(vec + [0] * (width - len(vec)))
    require(next(inp, None) is None)
    require(all(abs(x) <= 2**33 for row in y for x in row))

    text = '\n'.join(chunks[i].decode() for i in (0, 1, 7))
    text += '\n' + (chunks[32].decode() if label == 'III' else src)

    def scalar(key):
        pat = r'def ' + key + r' : (?:Nat|Int) := (?:\(nat_lit )?(\d+)'
        values = re.findall(pat, text)
        require(len(values) == 1, 'Non-unique constant ' + key)
        return int(values[0])

    def matrix(key):
        mat = text.split('def ' + key + ' : ', 1)[1].split(']]', 1)[0]
        tokens = re.findall(r'Int\.(ofNat|negSucc) \(nat_lit (\d+)\)', mat)
        values = [int(t) if s == 'ofNat' else -int(t)-1 for s, t in tokens]
        require(len(values) == 576)
        return [values[i:i + 24] for i in range(0, 576, 24)]

    out = {k: scalar(k) for k in ('QDD', 'QD', 'QL', 'QO', 'S', 'KB', 'EB', 'BP', 'EI')}
    require((out['QL'], out['QO'], out['KB'], out['EB']) == (ql, qo, 52, 104))
    target = r'(\d+) \* \(2\*t\*q\*a\*d\) ≤\s+(\d+) \* \(p\*'
    num, den = re.search(target, text).groups()
    require(f'trN2 {len(y[0])} ce.y1m ce.LN ce.DN' in text)
    out.update(DDN=matrix('DDN'), DN=matrix('DN'), LN=ln, Y1M=y,
               target=Fraction(int(num), int(den)))
    return out


def dot(a, b):
    require(len(a) == len(b))
    return sum(x*y for x, y in zip(a, b))


def projection(data):
    inv = data['DN']
    for i, row in enumerate(data['DDN']):
        for j, col in enumerate(zip(*inv)):
            require(dot(row, col) == (i == j) * data['QD'] * data['QDD'],
                    'Gram inverse identity failed')
    # Integer H = LN * Y1M. Divide by both powers of the 2^33 grid
    # denominator and both mixed-moment scales, then by the inverse scale.
    h = [[dot(row, col) for col in zip(*data['Y1M'])] for row in data['LN']]
    d = data['QD'] * data['QL']**2 * 2**66

    def trace(start, stop):
        hpart = [row[start:stop] for row in h]
        p = sum(inv[i][j] * dot(hpart[i], hpart[j]) for i in range(24) for j in range(24))
        return Fraction(p, d)

    old, full = trace(0, 77), trace(0, 156)
    require(full == old + trace(77, 156) and full > old, 'Projection decomposition failed')
    return old, full


def dec(x):
    with localcontext() as ctx:
        ctx.prec = 32
        return Decimal(x.numerator) / x.denominator


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path, help='Sharp Dyads III Distinct v8 Solution.lean')
    cli.add_argument('--prior', type=Path, nargs=2, metavar=('II', 'NOVARAX'),
                     help='check the two baseline extracts against archived Lean files')
    args = cli.parse_args()
    data = extract(args.source, 'III')
    p77, p156 = projection(data)
    baselines = json.loads(Path(__file__).with_name('baselines.json').read_text('utf-8'))
    targets = {'II': Fraction(17151235688052, 2*10**13),
               'NovaraX': Fraction(8575617937276434415107415849767897248071, 10**40),
               'III': Fraction(17151236062150, 2*10**13)}
    require(targets['III'] == data['target'])
    if args.prior:
        for name, path in zip(('II', 'NovaraX'), args.prior):
            old = extract(path, name)
            for key in ('QDD', 'QD', 'QL', 'QO', 'S', 'KB', 'EB', 'DDN', 'DN', 'LN'):
                require(old[key] == data[key], f'{name} mismatch for {key}')
            require(old['Y1M'] == [row[:77] for row in data['Y1M']], 'Factor prefix changed')
            require(old['target'] == targets[name])
            for key in ('BP', 'EI'):
                require(old[key] == int(baselines[name][key]), f'{name} mismatch for {key}')
            print(name, 'source, projection inputs, midpoint totals and target agree')

    t = data['S'] << data['KB']
    results = {}
    for name, target in targets.items():
        src = data if name == 'III' else baselines[name]
        p = p156 if name == 'III' else p77
        a = Fraction(int(src['BP']), 2*t*data['QO'])
        e = Fraction(int(src['EI']), 2*t*2**data['EB'])
        k = p + a - e
        scale = 10**40 if name == 'NovaraX' else 2*10**13
        require(target <= k < target + Fraction(1, scale), f'{name} rounding failed')
        results[name] = (p, a, e, k)
        print(name)
        for key, value in [('P', p), ('A', a), ('E', e), ('K', k), ('K - target', k-target)]:
            print(f'  {key:10s} {dec(value)}')

    require(targets['III'] > targets['NovaraX'] > targets['II'])
    require(2*targets['III'] - 1 == Fraction(715123606215, 10**12))
    p, a, e, k = results['III']
    for name in ('II', 'NovaraX'):
        po, ao, eo, ko = results[name]
        gain = k - ko
        require(gain == (p-po) + (a-ao) + (eo-e) and gain > 0)
        print('III minus', name)
        print('  Published difference (percentage points)', dec(100*(targets['III'] - targets[name])))
        print('  Unrounded K difference (proportion)', dec(gain))
        for key, term in [('delta P', p-po), ('delta A', a-ao), ('-delta E', eo-e)]:
            print(f'  {key:9s} {dec(term)}  ({dec(100*term/gain):.6f}% of K difference)')
    print('III simple-zero consequence (%)', dec(100*(2*targets['III'] - 1)))


if __name__ == '__main__':
    main()
