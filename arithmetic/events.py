"""Recompute the 31,221 v8 midpoint events and compare all eight subsets.

Only the archived III source is decoded. No Lean code is executed. The
coefficient and norm input tables are taken as given. This arithmetic
calculation tests the interaction of three fixed additions to the factors.
It does not re-optimise them or supply a new formal verification.
"""
import argparse
import json
import re
from collections import defaultdict
from fractions import Fraction
from math import isqrt
from pathlib import Path

from check import dec, dot, projection, require
from unpack import read_bytes

# Decoder references below refer to the expanded v8 chunks, numbered from 0.


def exact(n, d):
    q, r = divmod(n, d)
    require(r == 0, 'Expected exact division')
    return q


def root(n, d, degree=2):
    """Return the least integer a with d*a**degree >= n, degree 2 or 4."""
    a = isqrt(n // d)
    if degree == 4:
        a = isqrt(a)
    return a + (a**degree * d < n)


def key(fs):
    return sum(257**j for j in fs)


def pair(x, y):
    # A symmetric tuple replaces the single large integer used by Lean.
    return min(x, y), max(x, y)


def read_events(path):
    _, bits, packed, parts = read_bytes(path, 'III')
    inp = iter(packed)

    def u():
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

    def scaled():
        return z() << u()

    # Chunk 00, tableStrings. Compute the full raw pairing matrix and the
    # coordinate change. Each dictionary key is a sorted monomial.
    m, n, qo, od = u(), u(), u(), u()
    require((m, n) == (191, 181))
    omega = [[0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i, m):
            omega[i][j] = omega[j][i] = scaled()
    ef, nl = u(), u()

    def transform(word):
        v, p = z(), u()
        require(ef >= p or v == 0)
        return word, v << max(0, ef - p)

    fac = []
    for i in range(nl):
        fac.append([transform(())] + [transform((j,)) for j in range(i + 1)])
    for j in range(u()):
        fac.append([transform((j + nl,))])

    def expansion(fs):
        cur = {(): 1}
        for f in fs:
            nxt = defaultdict(int)
            for w, c in cur.items():
                for w2, c2 in fac[f]:
                    nxt[tuple(sorted(w + w2))] += c * c2
            cur = {w: c for w, c in nxt.items() if c}
        return cur

    # Localising weights from readTransformAndLint and locWeights. Work on
    # the common scale 2**ef, keeping the divisions exact.
    mode, pgrid, dl = u(), u(), u()
    widths, gs = seq(), seq()
    require(mode == 0 and pgrid == 20)
    unit = 1 << ef
    r10, r11 = [v for _, v in fac[0]]
    r20, r21, r22 = [v for _, v in fac[1]]
    x2 = exact(-dl * unit, r22)
    x1 = exact(dl * unit - 2 * x2 * r21, 2 * r11)
    x0 = exact(-x1 * r10 - x2 * r20, unit)
    alpha = [exact(dl * unit, pgrid * f[0][1]) for f in fac[nl:]]

    def lint(a, b):
        def ph(k):
            return min(b, max(0, a - k))
        h = pgrid // 2
        p = ph(h - 1)
        return [x * p for x in (x0, x1, x2)] + [
            f * (ph(k) - (h - k)*p if k < h - 1 else ph(k + 1))
            for k, f in enumerate(alpha)]

    def weights(mu, mult, a, b):
        if not mu:
            return [((0, 0), mult)]
        wa, wb = widths[a], widths[b]
        la, lb = lint(wa, wb), lint(wb, wa)
        c = dl//20 * min(wa, wb) - dl//400 * mu * wa * wb - la[0] - lb[0]
        ww = [((0, 0), mult * c)]
        for j, g in enumerate(gs):
            ww.extend([((257**g, 0), -mult * la[1+j]), ((0, 257**g), -mult * lb[1+j])])
        return [(slot, w) for slot, w in ww if w]

    words = {seq(): idx for idx in range(m)}
    require(len(words) == m)
    rows, codes, coord_data = [], [], []
    for _ in range(n):
        fs = seq()
        codes.append(key(fs))
        coord_data.append((u(), z()))
        if u() == 0:
            row = {words[w]: c for w, c in expansion(fs).items()}
            den = 1 << (len(fs) * ef)
        else:
            den = u() << u()
            row = {u(): scaled() for _ in range(u())}
        rows.append((row, den))

    # Signed moments and the associated norm bounds, all as integers.
    signed, diag, norms = {}, [], []
    for i, (row, den) in enumerate(rows):
        r = [sum(c * omega[j][k] for j, c in row.items()) for k in range(m)]
        for j in range(i, n):
            vec, d = rows[j]
            value = exact(sum(r[k] * v for k, v in vec.items()) * qo, d * den * od)
            signed[pair(codes[i], codes[j])] = value
            if i == j:
                diag.append(value)
                ex, inc = coord_data[i]
                norms.append((root(value << (2 * ex), qo) + inc, ex))

    # Original grid factors, read as ordinary signed integer vectors.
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

    # Chunk 00, blockText. Direct dot products and dictionaries replace
    # packed products, ordering and merge passes. Keep the old Y here.
    blocks = []
    require(u() == 13)
    for _ in range(13):
        mu, mult = u(), u()
        require(mu < 255)
        groups = []
        for _ in range(u()):
            terms = [(z(), key(seq()), key(seq())) for _ in range(u())]
            cells = [(u(), u()) for _ in range(u())]
            groups.append((terms, cells))
        coeff = defaultdict(int)
        wt = {}
        for i, (ts, rs) in enumerate(groups):
            for j, (tt, rr) in enumerate(groups[i:], i):
                acc = defaultdict(int)
                for v, ri in rs:
                    for w, rj in rr:
                        prod = dot(factors[ri], factors[rj]) * (1 if i == j else 2)
                        if not prod:
                            continue
                        if (v, w) not in wt:
                            wt[v, w] = weights(mu, mult, v, w)
                        for slot, value in wt[v, w]:
                            acc[slot] += prod * value
                for (p, q), value in acc.items():
                    for a, left, right in ts:
                        for b, other_left, other_right in tt:
                            k = pair(p + left + other_right, q + right + other_left)
                            coeff[k] += a * b * value
        blocks.append(dict(coeff))

    splits = {}
    for _ in range(u()):
        code = pair(key(seq()), key(seq()))
        splits[code] = ((u(), u()), (u(), u()))
    ntaps, ql, ld = u(), u(), u()
    require(ntaps == 24)
    ln = []
    for _ in range(ntaps):
        raw = [scaled() for _ in range(m)]
        ln.append([exact(ql * sum(raw[j] * v for j, v in row.items()), den * ld)
                   for row, den in rows])

    # Reconstruct the remaining norm bounds, including fourth roots,
    # and align them with the symmetric product keys.
    nt = {}
    for _ in range(u()):
        left, right = seq(), seq()
        nt[left, right] = scaled()
    mode, count, nd = u(), u(), u()
    require(mode == 0)
    others = []
    for _ in range(count):
        fs = seq()
        kind, ex = u(), u()
        if kind == 2:
            expanded = expansion(fs)
            sq = sum(v * w * nt.get((a, b), nt.get((b, a), 0))
                     for a, v in expanded.items() for b, w in expanded.items())
            bound = root(sq << (2*ex), nd << (2*ef*len(fs)))
        else:
            ia, ib = u(), u()
            bound = root((diag[ia] * diag[ib]) << (4*ex), qo*qo, 4)
        others.append((bound + z(), ex))

    def side(k, i):
        return ((1 << 52) + 1, 52) if k == 0 else (norms if k == 1 else others)[i]

    def entry(a, b):
        x, e = a
        y, f = b
        return x * y << (104 - e - f)

    bounds = {k: entry(side(*a), side(*b)) for k, (a, b) in splits.items()}
    for i, x in enumerate(codes):
        for j in range(i, n):
            bounds[pair(x, codes[j])] = entry(norms[i], norms[j])
    require(len(bounds) == 31221 and len(signed) == 16471)

    require(all(abs(o) * 2**104 <= bounds[k] * qo for k, o in signed.items()),
            'A signed moment lies outside the absolute moment bound')

    # Insert the three additions as separate arrays, with 2**33 units.
    extra = []
    for width in (79, 129, 122):
        require(u() == width)
        x = []
        for _ in range(n):
            vec = [z() * 16 for _ in range(u())]
            require(len(vec) <= width)
            x.append(vec + [0] * (width - len(vec)))
        extra.append(x)
    require(next(inp, None) is None)
    ynew = [a + b for a, b in zip(y, extra[0])]

    text = '\n'.join(parts[i].decode() for i in (1, 7, 32))

    def scalar(name):
        pat = r'def ' + name + r' : (?:Nat|Int) := (?:\(nat_lit )?(\d+)'
        values = re.findall(pat, text)
        require(len(values) == 1, 'Non-unique constant ' + name)
        return int(values[0])

    def matrix(name):
        mat = text.split('def ' + name + ' : ', 1)[1].split(']]', 1)[0]
        tokens = re.findall(r'Int\.(ofNat|negSucc) \(nat_lit (\d+)\)', mat)
        values = [int(t) if s == 'ofNat' else -int(t)-1 for s, t in tokens]
        require(len(values) == 576)
        return [values[i:i + 24] for i in range(0, 576, 24)]

    def pairs(name):
        row = text.split('def ' + name + ' : ', 1)[1].split('\n')[0]
        pat = r'Int\.(ofNat|negSucc) \(nat_lit (\d+)\)\), \(nat_lit (\d+)\)'
        return [(int(k) if s == 'ofNat' else -int(k)-1, int(f))
                for s, k, f in re.findall(pat, row)]

    out = {k: scalar(k) for k in ('QDD', 'QD', 'QL', 'QO', 'S', 'BP', 'EI')}
    require((out['QL'], out['QO']) == (ql, qo))
    out.update(DDN=matrix('DDN'), DN=matrix('DN'), LN=ln, Y1M=ynew)
    lam, sig, cq, bq = pairs('lamD'), pairs('sigD')[0], pairs('cqD'), scalar('bq')
    require(len(lam) == 3 and len(cq) == 181)
    t = out['S'] << 52
    cm, cl = exact(t, scalar('Smom')), exact(t, scalar('Sloc'))

    # First-row corrections in chunk 00, corr and corrRow.
    def corr(c, j):
        v, e = lam[c]
        si, se = sig
        a, b = cq[j]
        base = ([t, t//2, 0][c] - (t >> (e+1))*v*(1-c)) if j == 0 else 0
        qv = (t >> (e+se))*v*si if j == bq else 0
        return base + qv + (t >> (e+b))*v*a

    # Class assignments from chunk 06, blocks. Blocks 1, 8 and 10 are
    # reused in the last two classes. Only blocks 4, 5 and 6 are local.
    cls = [defaultdict(int) for _ in range(3)]
    assignment = [(0,), (1, 2), (0,), (0,), (1,), (2,), (2,), (0,),
                  (1, 2), (0,), (1, 2), (1,), (2,)]
    for j, cs in enumerate(assignment):
        for k, val in blocks[j].items():
            if val:
                require(k in bounds)
                for c in cs:
                    cls[c][k] -= val * (cl if j in (4, 5, 6) else cm)
    for j, k in enumerate(codes):
        for c in range(3):
            cls[c][pair(codes[0], k)] += corr(c, j)

    # Chunk 00, lines 667–696. The first appended factor augments Y
    # horizontally, hence its Gram increment is computed separately too.
    increments = []
    for x in extra:
        changes = {}
        for i, code in enumerate(codes):
            for j in range(i, n):
                changes[pair(code, codes[j])] = -cm * dot(x[i], x[j]) * (4 if i == j else 8)
        increments.append(changes)
    out.update(cls=cls, increments=increments, signed=signed, bounds=bounds)
    # Chunk 32, chunks and step. Undo the common factors removed from
    # each pair of suffix witnesses and retain all 28 expected pairs.
    code = parts[32].decode()
    scale_b = int(re.search(r'toInt! \* (\d+)', code).group(1))
    scale_e = int(re.search(r'toNat! \* (\d+)', code).group(1))
    words = re.search(r'liftCoreM <\| chunks "([0-9 -]+)"', code).group(1).split()
    require(len(words) == 56 and "def stepSize : Nat := 1120" in code)
    out['suffix'] = [(int(b)*scale_b, int(e)*scale_e)
                     for b, e in zip(words[::2], words[1::2])]
    require(out['suffix'][-1] == (0, 0))
    return out


def sums(out, mask):
    """Chunk 32, credit and payment, with the centre recomputed for each subset."""
    credit = payment = 0
    # Lean uses a packed key PM * min + max. Its ordering agrees with
    # lexicographic order on the integer pairs. Check every v8 suffix.
    for i, k in enumerate(sorted(out['bounds']), 1):
        w = out['bounds'][k]
        v = [out['cls'][c].get(k, 0) +
             (out['increments'][c].get(k, 0) if (mask >> c) & 1 else 0)
             for c in range(3)]
        a, b = min(v), max(v)
        if k in out['signed']:
            credit += (a+b) * out['signed'][k]
            payment += (b-a) * w
        else:
            payment += 2 * max(-a, b) * w
        if mask == 7 and (i % 1120 == 0 or i == len(out['bounds'])):
            suffix = out['suffix'][(i - 1) // 1120]
            require((out['BP'] - credit, out['EI'] - payment) == suffix,
                    f'Suffix witness mismatch at event {i}')
    return credit, payment


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path, help='Sharp Dyads III Distinct v8 Solution.lean')
    data = read_events(cli.parse_args().source)
    p77, p156 = projection(data)
    old = json.loads(Path(__file__).with_name('baselines.json').read_text('utf-8'))['II']
    print('Events', len(data['bounds']), 'including', len(data['signed']), 'signed keys')
    print('Checked abs(O) <= B for every signed key with exact integers.')
    print('Classes: 1 simple, 2 double, 3 triple or higher')
    print('Factors  Signed credit A                  Error E                          K')
    values = []
    for mask in range(8):
        credit, payment = sums(data, mask)
        if mask in (0, 7):
            ref = data if mask else old
            require((credit, payment) == (int(ref['BP']), int(ref['EI'])),
                    'Midpoint totals disagree for ' + ('III' if mask else 'II'))
        t = data['S'] << 52
        a = Fraction(credit, 2*t*data['QO'])
        e = Fraction(payment, 2*t*2**104)
        value = (p156 if mask & 1 else p77) + a - e
        values.append(value)
        label = '+'.join(str(c+1) for c in range(3) if (mask >> c) & 1) or 'none'
        print(f'{label:8} {dec(a):.25f}      {dec(e):.25f}      {dec(value):.25f}')
    require(all(v < values[0] for v in values[1:7]) and values[0] < values[7],
            'The subset comparison failed')
    require([int(values[i] * (2 * 10**13)) for i in (0, 7)] == [17151235688052, 17151236062150],
            'Scaled floors disagree with the published numerators')
    print('All 28 v8 suffix pairs agree after 27 blocks of 1,120 events and a final 981.')
    print('Exact endpoint totals, scaled floors and all six subset comparisons passed.')


if __name__ == '__main__':
    main()
