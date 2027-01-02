"""Exact checks for (2,10) whist designs. See README.md. Python 3.10+."""

import json
from collections import Counter
from hashlib import sha256
from itertools import chain, combinations, permutations, product
from pathlib import Path


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def check(v, rounds, hole=1, simple=True):
    # Abel et al., Defs. 1.1 and 2.4. Hole size 1 is the one-bye case.
    require((not hole or v % hole == 0) and (v - hole) % 10 == 0, "parameters")
    partner = [bytearray(v) for x in range(v)]
    opponent = [bytearray(v) for x in range(v)]
    seen = set()
    count = 0
    for r, games in enumerate(rounds):
        require(r < v - (hole == 0) and len(games) == (v - hole) // 10, "class size")
        lo = (r // hole) * hole if hole else 0
        played = set(range(lo, lo + hole))
        for game in games:
            require(len(game) == 10, "size")
            for i, x in enumerate(game):
                require(type(x) is int and 0 <= x < v and x not in played, "player")
                played.add(x)
                for j in range(i):
                    y = game[j]
                    row = partner if i // 2 == j // 2 else opponent
                    row[min(x, y)][max(x, y)] += 1
            key = tuple(sorted(game))
            if simple:
                require(key not in seen, "repeat")
                seen.add(key)
        require(len(played) == v, "class partition")
        count += 1
    require(count == v - (hole == 0), "class count")
    for x, y in combinations(range(v), 2):
        different = int(not hole or x // hole != y // hole)
        require(partner[x][y] == different, "partner")
        require(opponent[x][y] == 8 * different, "opponent")
    return len(seen)


def check_unequal_frame(groups, partial_rounds, simple=True):
    # Abel et al., Def. 2.4 for arbitrary (possibly unequal) group sizes.
    v = len(groups)
    sizes = Counter(groups)
    require(v > 0 and set(sizes) == set(range(len(sizes))), "groups")
    partner = [bytearray(v) for _ in range(v)]
    opponent = [bytearray(v) for _ in range(v)]
    seen = set()
    missed = Counter()
    for hole, games in partial_rounds:
        require(hole in sizes, "hole")
        missed[hole] += 1
        g = sizes[hole]
        require((v - g) % 10 == 0 and len(games) == (v - g) // 10, "class size")
        played = {x for x, grp in enumerate(groups) if grp == hole}
        for game in games:
            require(len(game) == 10, "size")
            for i, x in enumerate(game):
                require(type(x) is int and 0 <= x < v and x not in played, "player")
                played.add(x)
                for j in range(i):
                    y = game[j]
                    row = partner if i // 2 == j // 2 else opponent
                    row[min(x, y)][max(x, y)] += 1
            key = tuple(sorted(game))
            if simple:
                require(key not in seen, "repeat")
                seen.add(key)
        require(len(played) == v, "class partition")
    require(missed == sizes, "class count")
    for x, y in combinations(range(v), 2):
        different = int(groups[x] != groups[y])
        require(partner[x][y] == different, "partner")
        require(opponent[x][y] == 8 * different, "opponent")
    return len(seen)


def rotational():
    raw = Path(__file__).with_name("cert161.json").read_bytes()
    require(
        sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        == "90f197424d0c72f66d85db7cbf003934a0a1dfebeb1aa460b77db244458adaae",
        "certificate",
    )
    data = json.loads(raw)
    pairs = data["starter_round_0"]
    require((data["v"], data["n"]) == (161, 16) and len(pairs) == 16, "metadata")
    require(all(len(g) == 5 and all(len(t) == 2 for t in g) for g in pairs), "teams")
    initial = [tuple(x for t in g for x in t) for g in pairs]
    require(sorted(x for g in initial for x in g) == list(range(1, 161)), "starter")
    dif = Counter()
    for g in initial:
        for i, j in permutations(range(10), 2):
            if max(g[i], g[j]) < 160:
                dif[(g[i] - g[j]) % 160, i // 2 == j // 2] += 1
    for d in range(1, 160):
        require(dif[d, True] == (d != 80), "partner delta")
        require(dif[d, False] == 8 - (d % 16 == 0 and d != 80), "opponent delta")
    require(any(set(t) == {80, 160} for g in pairs for t in g), "fixed partner")
    result = [
        [tuple(160 if x == 160 else (x + r) % 160 for x in g) for g in initial]
        for r in range(160)
    ]
    result.append(
        [tuple(c + 16 * k + b for k in range(5) for b in (0, 80)) for c in range(16)]
    )
    return result


def prime(v):
    # Partition nonzero elements by their tenth power, pair antipodes.
    buckets = {}
    for x in range(1, (v + 1) // 2):
        buckets.setdefault(pow(x, 10, v), []).extend((x, v - x))
    return [
        [tuple((x + t) % v for x in row) for row in buckets.values()] for t in range(v)
    ]


def frame11(vary=True):
    for j, r in product(range(11), range(10)):
        if r == 9:
            yield [
                tuple(
                    10 * ((j + x) % 11) + i for x in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5)
                )
                for i in range(10)
            ]
        else:
            rows = [9, r] + [(r + i) % 9 for i in (1, -1, 2, -2, 3, -3, 4, -4)]
            c = list(range(1, 11))
            if vary:
                c[0], c[r] = c[r], c[0]
            yield [
                tuple(10 * ((j + s * c[i]) % 11) + i for i in rows)
                for s in range(1, 11)
            ]


def frame12():
    directions = [(1, k) for k in range(11)] + [(0, 1)]
    index = {
        ((a * t) % 11, (b * t) % 11): 10 * i + t - 1
        for i, (a, b) in enumerate(directions)
        for t in range(1, 11)
    }
    for x, y in sorted(index, key=index.get):
        yield [
            tuple(
                index[(x + u * t) % 11, (y + w * t) % 11]
                for k in range(1, 6)
                for t in (k, -k)
            )
            for u, w in directions
            if (x * w - y * u) % 11
        ]


def frame13():
    # Transcribed from Example 2.5, p. 6. Order by residue then quotient.
    blocks = [
        (11, 45, 82, 10, 112, 80, 122, 55, 64, 126),
        (87, 51, 63, 47, 68, 14, 59, 96, 119, 97),
        (20, 61, 75, 40, 18, 38, 128, 125, 69, 54),
        (127, 46, 92, 41, 123, 3, 24, 43, 9, 116),
    ]
    label = [10 * (x % 13) + x // 13 for x in range(130)]
    for t in sorted(range(130), key=label.__getitem__):
        yield [
            tuple(label[(t + x * m) % 130] for x in g)
            for m in (1, 81, 81**2)
            for g in blocks
        ]


def td(q):
    if q == 16:
        powers = [1]
        for i in range(14):
            z = powers[-1] << 1
            powers.append(z if z < 16 else z ^ 19)
        require(sorted(powers) == list(range(1, 16)), "field")

        def linear(a, j, b):
            return (
                b
                if a * j == 0
                else b ^ powers[(powers.index(a) + powers.index(j)) % 15]
            )
    else:
        require(q == 17, "field order")

        def linear(a, j, b):
            return (a * j + b) % 17

    lines = [
        [linear(a, j, b) for j in range(13)] for a, b in product(range(q), repeat=2)
    ]
    for i, j in combinations(range(13), 2):
        require(
            {(l[i], l[j]) for l in lines} == set(product(range(q), repeat=2)),
            "TD projection",
        )
    return lines


def inflate(sizes, lines, frames, fillers):
    starts = [10 * sum(sizes[:i]) for i in range(len(sizes))]
    inf = 10 * sum(sizes)
    through = [[] for _ in range(inf // 10)]
    for line in lines:
        base = [s + 10 * x for s, x, w in zip(starts, line, sizes) if x < w]
        mapping = [a + i for a in base for i in range(10)]
        for j, a in enumerate(base):
            through[a // 10].append((frames[len(base)], mapping, 10 * j))
    last = []
    for s, w in zip(starts, sizes):
        if not w:
            continue
        f = fillers[w]
        col = list(range(s, s + 10 * w)) + [inf]
        last.extend(tuple(col[x] for x in g) for g in f[-1])
        for i in range(10 * w):
            games = [tuple(col[x] for x in g) for g in f[i]]
            for frame, mapping, off in through[(s + i) // 10]:
                games.extend(tuple(mapping[x] for x in g) for g in frame[off + i % 10])
            yield games
    yield last


# Finite sign patterns for the general 40-label construction.
def table(n):
    def chi(x):
        if x < 0:
            return -chi(-x)
        if x < 2:
            return x
        for i, p in enumerate([2, 3, 5, 7, 11]):
            if x % p == 0:
                return chi(x // p) * (-1 if (n >> i) & 1 else 1)

    r = [1, 2, 3, 4, 5 if n % 16 != 9 else 7]
    r += [-x for x in r]
    return [chi(x) for x in r] + [chi(x - y) for x in r for y in r]


def subspace(p):
    dim = 3 if p == 3 else 2
    zero = (0,) * dim

    def scale(a, t):
        return tuple(x * t % p for x in a)

    def add(a, b):
        return tuple((x + y) % p for x, y in zip(a, b))

    reps = []
    idx = {}
    for a in product(range(p), repeat=dim):
        if a == zero or a in idx:
            continue
        for t in range(1, p):
            idx[scale(a, t)] = len(reps), 1 if pow(t, (p - 1) // 2, p) == 1 else -1
        reps.append(a)

    def chi(n, x):
        if x == zero:
            return 0
        k, s = idx[x]
        return -s if n >> k & 1 else s

    def maps(x):
        yield x[1:] + x[:1]
        yield ((x[0] + x[1]) % p,) + x[1:]
        yield (x[0] * 3 % p if p == 7 else -x[0] % p,) + x[1:]

    perms = list(zip(*(maps(x) for x in reps)))
    seen = set()
    for n in range(2 ** len(reps)):
        if n in seen:
            continue
        todo = [n]
        seen.add(n)
        while todo:
            k = todo.pop()
            for perm in perms:
                m = sum((chi(k, x) < 0) << i for i, x in enumerate(perm))
                if m not in seen:
                    seen.add(m)
                    todo.append(m)
        if p == 3:
            r = [reps[i] for i in (0, 1, 4, 5, 8)]
        else:
            r = [scale(x, t) for x in reps[:2] for t in (1, 2, 3)][:5]
        r = r + [scale(x, -1) for x in r]
        yield (
            p * 10000 + n,
            [chi(n, x) for x in r]
            + [chi(n, add(x, scale(y, -1))) for x in r for y in r],
        )


def patterns():
    d = {i: table(i) for i in range(16)}
    d[25] = table(25)
    for p in (3, 7):
        d.update(subspace(p))
    return d


def mul(a):
    return 5 * (3 * (a // 5) % 8) + a % 5


def sub(a, b):
    return 5 * ((a // 5 - b // 5) % 8) + (a - b) % 5


def check_pattern(t, games):
    assert len(games) == 5
    counts = [Counter(), Counter(), Counter()]

    def name(a, sgn):
        assert sgn in (1, -1)
        return a if sgn == 1 else mul(a)

    for i, g in enumerate(games):
        w = 1 if i < 2 else 2
        assert len(g) == 5 and all(len(team) == 2 for team in g)

        def tau(x):
            return mul(x // 11) * 11 + 1 + (x % 11 + 4) % 10

        if i < 2:
            assert {frozenset(map(tau, e)) for e in g} == {frozenset(e) for e in g}
        a = [divmod(x, 11) for pair in g for x in pair]
        assert all(0 <= u < 40 for u, c in a)
        assert sorted(c for u, c in a) == list(range(1, 11))
        for j, (u, c) in enumerate(a):
            counts[0][name(u, t[c - 1])] += w
            for k, (v, d) in enumerate(a):
                if j == k:
                    continue
                code = name(sub(u, v), t[10 * c + d - 1])
                counts[1 if j // 2 == k // 2 else 2][code] += w
    for count, total in zip(counts, [2, 2, 16]):
        assert count == Counter({a: total for a in range(40)})


DATA = json.loads(Path(__file__).with_name("seeds.json").read_text(encoding="utf-8"))
SEEDS = DATA["frames"]
ORDERS = (
    141,
    161,
    171,
    201,
    221,
    231,
    261,
    301,
    351,
    381,
    391,
    471,
    501,
    511,
    581,
    591,
    681,
    731,
    791,
    801,
    831,
    901,
    921,
    931,
    951,
    981,
    1121,
    1131,
    1141,
    1161,
    1191,
    1701,
    1711,
    1731,
    1751,
    1761,
    1771,
    1781,
    1791,
    2051,
    2071,
    2681,
)
TRUNCATED = {1761: (16, 0, 0), 1781: (16, 1, 1), 1791: (16, 0, 3), 2071: (17, 17, 3)}
FRAME = {
    h * q + 1: (h, q)
    for h, q in (
        map(int, k.split("_")) for k in SEEDS if k.count("_") == 1 and k[-1].isdigit()
    )
}
FRAME[2051] = (50, 41)


def translations(a, b, games):
    for t in range(a * b):

        def label(x, t=t):
            return a * b if x == a * b else b * ((x // b + t // b) % a) + (x + t) % b

        yield [tuple(map(label, g)) for g in games]


def product801():
    games = DATA["starter801"]
    require(sorted(chain.from_iterable(games)) == list(range(1, 801)), "starter801")
    for t in range(801):
        # Add three digits independently, with no carries between coordinates.
        def label(x, t=t):
            return sum(s * ((x // s + t // s) % d)
                       for s, d in ((267, 3), (89, 3), (1, 89)))

        yield [tuple(map(label, g)) for g in games]


def product261():
    games = DATA["starter261"]
    require(sorted(chain.from_iterable(games)) == list(range(1, 261)), "starter261")
    for t in range(261):
        # Add three digits independently, with no carries between coordinates.
        def label(x, t=t):
            return sum(s * ((x // s + t // s) % d)
                       for s, d in ((87, 3), (29, 3), (1, 29)))

        yield [tuple(map(label, g)) for g in games]


def product351():
    games = DATA["starter351"]
    require(sorted(chain.from_iterable(games)) == list(range(1, 351)), "starter351")
    for t in range(351):
        # Add four digits independently, with no carries between coordinates.
        def label(x, t=t):
            return sum(s * ((x // s + t // s) % d)
                       for s, d in ((117, 3), (39, 3), (13, 3), (1, 13)))

        yield [tuple(map(label, g)) for g in games]


def fixed501():
    games = DATA["starter501"]
    require(sorted(chain.from_iterable(games)) == list(range(1, 501)), "starter501")
    for t in range(500):
        # Add four digits independently, with no carries. Player 500 stays.
        def label(x, t=t):
            return 500 if x == 500 else sum(
                s * ((x // s + t // s) % d)
                for s, d in ((125, 4), (25, 5), (5, 5), (1, 5))
            )

        yield [tuple(map(label, g)) for g in games]
    # Cosets of the ten elements (c,x,0,0) with c even. Partners differ by 250.
    yield [
        tuple(c + 25 * x + r + e for x in range(5) for e in (0, 250))
        for c in (0, 125)
        for r in range(25)
    ]


def filler111(vary=True):
    def opp11(i):
        return tuple((i + s * k) % 11 for k in range(1, 6) for s in (1, -1))

    def inside(s, r):
        return tuple(110 if a == 10 else 11 * a + s for a in opp11(r))

    rounds = []
    for r in range(9):
        p = list(range(10))
        if vary:
            p[0], p[r] = p[r], p[0]
        labels = [9, r] + [(r + s * k) % 9 for k in range(1, 5) for s in (1, -1)]
        for s in range(11):
            rnd = [inside(s, r)]
            rnd.extend(
                tuple(11 * a + (s + z * (1 + p[a])) % 11 for a in labels)
                for z in range(1, 11)
            )
            rounds.append(rnd)
    for s in range(11):
        rnd = [inside(s, 9)]
        rnd.extend(tuple(11 * a + x for x in opp11(s)) for a in range(10))
        rounds.append(rnd)
    rounds.append([inside(s, 10) for s in range(11)])
    return rounds


def unequal_frame(v, also_frames=False):
    starter = DATA[f"starter{v}"]
    if v in (581, 591):
        w = v - 551
        expected = [a for a in range(550) if a % 11] + list(range(550, 550 + w))
        require(sorted(chain.from_iterable(starter)) == expected, f"starter{v}")

        def shift(x, t):
            return x if x >= 550 else sum(
                s * ((x // s + t // s) % d)
                for s, d in ((275, 2), (55, 5), (11, 5), (1, 11))
            )

        ord_pr = [
            [tuple(shift(x, t) for x in g) for g in starter] for t in range(550)
        ]
        specs = (
            ((0, (7, 8, 9)), (1, (7, 9, 8)), (4, (8, 7, 9)))
            if v == 581
            else ((1, (7, 8, 9)), (2, (7, 9, 8)), (3, (8, 7, 9)), (4, (9, 8, 7)))
        )
        ext_pr = []
        for k, tail in specs:
            f = (0, 1, 2, 3, 4, 5, 6) + tail
            for a in range(1, 11):
                ext_pr.append([
                    tuple(
                        55 * i + 11 * ((y + k * (i // 5)) % 5) + (a * f[i] + t) % 11
                        for x in range(5)
                        for i in (x, x + 5)
                    )
                    for y in range(5)
                    for t in range(11)
                ])
        if also_frames:
            groups = [x % 11 for x in range(550)] + [11] * w
            pr = [(t % 11, g) for t, g in enumerate(ord_pr)] + [(11, g) for g in ext_pr]
            check_unequal_frame(groups, pr)
        f51 = filler(50)
        fw = prime(w + 1)
        check(51, f51)
        check(w + 1, fw)
        for t in range(550):
            u, loc = t % 11, t // 11
            yield ord_pr[t] + [
                tuple(v - 1 if a == 50 else 11 * a + u for a in g) for g in f51[loc]
            ]
        for i in range(w):
            yield ext_pr[i] + [
                tuple(v - 1 if a == w else 550 + a for a in g) for g in fw[i]
            ]
        yield [
            tuple(11 * a + u for a in g) for u in range(11) for g in f51[50]
        ] + [tuple(550 + a for a in g) for g in fw[w]]
        return

    require(v == 1121, "unequal order")
    expected = [a for a in range(1010) if a % 101] + list(range(1010, 1120))
    require(sorted(chain.from_iterable(starter)) == expected, "starter1121")

    def shift(x, t):
        return x if x >= 1010 else sum(
            s * ((x // s + t // s) % d) for s, d in ((505, 2), (101, 5), (1, 101))
        )

    ord_pr = [
        [tuple(shift(x, t) for x in g) for g in starter] for t in range(1010)
    ]
    ext_pr = []
    for a, b, n, h in ((1, 4, 25, 1), (2, 86, 25, 1), (10, 91, 5, 0)):
        for c in (0, 1):
            for j in range(n):
                z = pow(2, (100 // n) * j, 101)
                ext_pr.append([
                    tuple(
                        p
                        for x in range(5)
                        for p in (
                            505 * c + 101 * x + (t + z * a * pow(95, x, 101)) % 101,
                            505 * (1 - c)
                            + 101 * ((x + h) % 5)
                            + (t + z * b * pow(95, (x + h) % 5, 101)) % 101,
                        )
                    )
                    for t in range(101)
                ])
    if also_frames:
        groups = [x % 101 for x in range(1010)] + [101] * 110
        pr = [(t % 101, g) for t, g in enumerate(ord_pr)] + [(101, g) for g in ext_pr]
        check_unequal_frame(groups, pr)
    f11 = prime(11)
    f111 = filler111()
    check(11, f11)
    check(111, f111)
    for t in range(1010):
        u, loc = t % 101, t // 101
        yield ord_pr[t] + [
            tuple(1120 if a == 10 else 101 * a + u for a in g) for g in f11[loc]
        ]
    for i in range(110):
        yield ext_pr[i] + [
            tuple(1120 if a == 110 else 1010 + a for a in g) for g in f111[i]
        ]
    yield [
        tuple(101 * a + u for a in g) for u in range(101) for g in f11[10]
    ] + [tuple(1010 + a for a in g) for g in f111[110]]


def direct(v):
    a, b, games = DATA["direct"][str(v)]
    require(
        a * b == v and sorted(x for g in games for x in g) == list(range(1, v)),
        "starter",
    )
    return translations(a, b, games)


def filler(h):
    if h == 90:
        base=[[53,3,47,7,89,27,80,66,49,25],[39,26,81,45,44,42,43,33,75,74],[60,37,70,12,57,11,82,19,64,58]]
        return [[tuple((m*a+r)%91 for a in G) for G in base for m in (1,16,74)]
                for r in range(91)]
    if h != 50:
        return prime(h + 1)
    rows = list(translations(1, 50, SEEDS["51_filler"]))
    rows.append(
        [tuple(i + 5 * j + k for j in range(5) for k in (0, 25)) for i in range(5)]
    )
    return rows


def add25(x, y):
    return 5 * ((x // 5 + y // 5) % 5) + (x + y) % 5


def label_shift(h, L, a, b):
    # Translate the inner label, leaving a possible layer fixed.
    if h == 60:
        return 15 * ((a // 15) ^ (b // 15)) + 5 * ((a // 5 + b // 5) % 3) + (a + b) % 5
    if h == 40:
        return 5 * ((a // 5 + b // 5) % 8) + (a + b) % 5
    if h == 50:
        return a // 25 * 25 + add25(a % 25, b)
    return a // L * L + (a + b) % L


def field_powers(q, g):
    """Return multiplication by the generator as a permutation of nonzero elements."""
    powers = []
    x = 1
    for _ in range(q - 1):
        powers.append(x)
        if q == 25:  # g=t, t^2=t+3 over F5
            x = 5 * ((x // 5 + x % 5) % 5) + 3 * (x // 5) % 5
        else:
            x = x * g % q
    require(x == 1 and sorted(powers) == list(range(1, q)), "primitive element")
    return {x: powers[(i + 1) % (q - 1)] for i, x in enumerate(powers)}


def test_two_shifts(seeds):
    log = {pow(3, j, 17): j for j in range(16)}
    names = [Counter(), Counter(), Counter()]
    for k, g in enumerate(seeds):
        c = k // 5
        weight = 1 if k % 5 < 2 else 2
        for i, (a, x) in enumerate(g):
            j, t = divmod(log[x], 2)
            require(t == ((a % 5 < 2) + c) % 2, "parity")
            names[0][a % 5, c, (a // 5 - c * j) % 8] += weight
            for l, (b, y) in enumerate(g):
                if i != l:
                    key = ((a // 5 - b // 5) % 8, (a - b) % 5, log[(x - y) % 17] % 2)
                    names[1 if l == i ^ 1 else 2][key] += weight
    for tab, w in zip(names, (2, 2, 16)):
        require(len(tab) == 80 and set(tab.values()) == {w}, "shift weights")


def starter_rows(h, q):
    # Player code aq+x in each seed. Convert to xh+a for the final labelling.
    if (h, q) == (50, 41):
        full = list(translations(7, 7, SEEDS["50_41_full"]))
        check(50, full, 0)
        for row in full:
            yield [
                tuple(((i + 1) * z % 41) * 50 + a for i, a in enumerate(game))
                for game in row
                for z in range(1, 41)
            ]
        yield [
            tuple(x * 50 + a for x in game) for a in range(50) for game in prime(41)[0]
        ]
        return
    two = h in (30, 50, 70) or (h == 10 and q != 173)
    L = h // 2 if two else h
    bases = [[] for _ in range(h // L)]
    raw = SEEDS[f"{h}_{q}"]
    r, g, b = {73: (2, 5, 2), 79: (3, 3, 4), 113: (4, 3, 2), 173: (4, 2, 1)}.get(
        q, (1, None, None)
    )
    if q == 29:
        r, g = (1 if h == 30 else 2), 2
    if q == 17:
        r, g = 2, 3
    if q == 25:
        g = 5
    if q == 13:
        g = 2
    if g is None:
        g = next(
            z for z in range(2, q) if len({pow(z, i, q) for i in range(q - 1)}) == q - 1
        )
    step = field_powers(q, g)
    m = (q - 1) // r
    decoded = []
    for k, game in enumerate(raw):
        require(len(game) == 5 and all(len(team) == 2 for team in game), "seed pairs")
        ids = [x for pair in game for x in pair]
        require(
            all(type(z) is int and 0 <= z < q * h * len(bases) for z in ids), "seed id"
        )
        (t,) = {z // (q * h) for z in ids}
        if h == 10 and two:
            t = int(k >= r)
        start = [divmod(z % (q * h), q) for z in ids]
        decoded.append(start)
        require(len({x for a, x in start} | {0}) == 11, "seed fields")
        if h == 10:
            half = bool(t)
            if half:
                for (a, x), (d, y) in zip(start[::2], start[1::2]):
                    require(
                        a // 5 == d // 5 and (a + d) % 5 == (x + y) % q == 0,
                        "opposite team",
                    )
        elif q == 17:
            half = k % 5 < 2
        else:
            half = k < (4 if q == 29 or h in (30, 50) else 2)

        def move(a, x, k=k):
            for _ in range(r):
                x = step[x]
            if h == 10:
                a = 5 * (a // 5) + b * a % 5 if two else a
            if h == 30:
                a = 15 * (a // 15) + (2 if q in (13, 29) else 11) * a % 15
            if h == 40:
                a = 5 * ((a // 5 + k // 5) % 8) + a % 5 if q == 17 else mul(a)
            if h == 50:
                a = 25 * (a // 25) + 5 * (-(a // 5) % 5) + a % 5
            if h == 60:
                a = (0, 30, 15, 45)[a // 15] + a % 15
            if h == 70:
                a = 35 * (a // 35) + 13 * a % 35
            return a, x

        cur = start
        for _ in range(m // 2 if half else m):
            bases[t].append(cur)
            cur = [move(a, x) for a, x in cur]

        def teams(row):
            return {frozenset(row[i : i + 2]) for i in range(0, 10, 2)}

        require(teams(cur) == teams(start), "matching under return")
    if q == 17:
        test_two_shifts(decoded)
    for base in bases:
        for u in range(L):
            yield [
                tuple(x * h + label_shift(h, L, a, u) for a, x in game) for game in base
            ]


def field_shift(rows, h, q):
    for y in range(q):
        idx = [(add25(x, y) if q == 25 else (x + y) % q) * h for x in range(q)]
        for row in rows:
            yield [tuple(idx[z // h] + z % h for z in g) for g in row]


def filled(h, q, rows):
    f = filler(h)
    check(h + 1, f)
    for i, row in enumerate(field_shift(rows, h, q)):
        j, r = divmod(i, h)
        yield row + [tuple(h * q if x == h else j * h + x for x in g) for g in f[r]]
    yield [tuple(j * h + x for x in g) for j in range(q) for g in f[h]]


def compose(q, a, b):
    frames = {11: list(frame11()), 12: list(frame12()), 13: list(frame13())}
    for k, f in frames.items():
        check(k * 10, f, 10)
    fillers = {
        1: prime(11),
        3: prime(31),
        q: rotational() if q == 16 else list(direct(171)),
    }
    for k, f in fillers.items():
        check(k * 10 + 1, f)
    return inflate([q] * 11 + [a, b], td(q), frames, fillers)


def schedule(v, also_frames=False):
    if v == 161:
        return rotational()
    if v == 261:
        return product261()
    if v == 801:
        return product801()
    if v == 351:
        return product351()
    if v == 501:
        return fixed501()
    if v in (581, 591, 1121):
        return unequal_frame(v, also_frames)
    if v in TRUNCATED:
        return compose(*TRUNCATED[v])
    if str(v) in DATA["direct"]:
        return direct(v)
    if v == 1191:
        h, q, rows = 70, 17, layer_check(G1191,35,17,3)
    elif v == 1711:
        h, q, rows = 90, 19, layer_check(G1711,45,19,2)
    elif v == 1701:
        h, q, rows = 100, 17, double_check()
    else:
        h, q = FRAME[v]
        rows = list(starter_rows(h, q))
    if also_frames:
        check(h * q, field_shift(rows, h, q), h)
    return filled(h, q, rows)


def controls():
    """Exercise both count channels and the independent simplicity condition."""
    row = prime(31)
    check(31, row)
    for n, msg in ((1, "partner"), (2, "opponent")):
        test = prime(31)
        a, b, c = test[0]
        if n == 1:
            test[0][0] = (a[0], a[2], a[1], *a[3:])
        else:
            test[0] = [b[:2] + a[2:], a[:2] + b[2:], c]
        try:
            check(31, test)
        except ValueError as exc:
            require(str(exc) == msg, "control")
        else:
            raise ValueError("bad counts accepted")
    check(110, frame11(False), 10, False)
    try:
        check(110, frame11(False), 10)
    except ValueError as exc:
        require(str(exc) == "repeat", "repeat control")
    else:
        raise ValueError("repeated game accepted")
    check(111, filler111(False), 1, False)
    try:
        check(111, filler111(False))
    except ValueError as exc:
        require(str(exc) == "repeat", "filler111 repeat control")
    else:
        raise ValueError("repeated 111 filler game accepted")
    f13 = list(frame13())
    g13 = [x // 10 for x in range(130)]
    pr13 = [(i // 10, rnd) for i, rnd in enumerate(f13)]
    check_unequal_frame(g13, pr13)
    bad_pr = list(pr13)
    g0 = list(bad_pr[0][1])
    a = g0[0]
    g0[0] = (a[0], a[2], a[1], *a[3:])
    bad_pr[0] = (0, g0)
    try:
        check_unequal_frame(g13, bad_pr)
    except ValueError as exc:
        require(str(exc) == "partner", "unequal frame control")
    else:
        raise ValueError("bad unequal frame accepted")


def ingredients():
    table = table629()
    check_powers(table)
    check(131,full10(powers_prime(table,13,2),13))
    rows = double_check(True)
    check(850,field_shift(rows,50,17),50)
    check(851,filled(50,17,rows))
    print("PASS 512 sign words and examples at 131 and 851",flush=True)
    controls()
    signs = patterns()
    require(len(signs) == 23, "pattern count")
    for k, t in signs.items():
        check_pattern(t, DATA["patterns"][str(k)])
    check(40, translations(1, 39, SEEDS["40_11_full"]), 0, False)
    for h, q in [(30, 29), (60, 29), (50, 71), (60, 23)]:
        check(h * q, field_shift(list(starter_rows(h, q)), h, q), h, False)
    for qs in [(31, 59), (19, 71), (19, 23)]:
        require(
            {pow(2, (q - 1) // 2, q) == 1 for q in qs} == {True, False}, "signs of two"
        )
    require(
        {x for x in range(15) if 5 * x % 15 == 0} == {(-3 * x) % 15 for x in range(15)},
        "kernel",
    )
    print(
        "PASS auxiliary frames, 40-player ingredient and 23 sign patterns", flush=True
    )


def exporting(rounds, stream):
    stream.write("[")
    for r, games in enumerate(rounds):
        if r:
            stream.write(",\n")
        json.dump(
            [[g[i : i + 2] for i in range(0, 10, 2)] for g in games],
            stream,
            separators=(",", ":"),
        )
        yield games
    stream.write("]\n")


def main():
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("orders", nargs="*", type=int, help="player counts v")
    parser.add_argument(
        "--export", type=Path, help="write schedules to a new directory"
    )
    parser.add_argument(
        "--frames", action="store_true", help="check all frame ingredients separately"
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("run without -O for finite pattern checks")
    if set(args.orders) - set(ORDERS):
        parser.error("supported player counts: " + str(ORDERS))
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
    if args.frames:
        ingredients()
    for v in dict.fromkeys(args.orders or ORDERS):
        for alt in range(1 + (v == 2051)):
            rows = compose(17, 17, 1) if alt else schedule(v, args.frames)
            tag = str(v) + ("-td" if alt else "")
            if args.export:
                with (args.export / (tag + ".json")).open(
                    "x", encoding="ascii"
                ) as stream:
                    count = check(v, exporting(rows, stream))
            else:
                count = check(v, rows)
            print("PASS", tag, "rounds", v, "distinct games", count, flush=True)




# Layer exchange. See FRAMES.md for the seed encoding.
G1711 = [
    [[1465,84],[625,942],[1288,422],[786,1479],[1646,611]],
    [[12,382],[862,1252],[130,571],[972,1443],[755,1601]],
    [[1233,933],[1643,1297],[472,1595],[1483,602],[528,1052]],
    [[181,223],[350,194],[301,801],[1028,341],[505,989]],
    [[1529,1542],[543,245],[270,1078],[1160,485],[442,1115]],
    [[48,268],[907,1462],[370,802],[1100,30],[830,917]],
    [[666,764],[433,154],[828,340],[926,349],[735,1416]],
    [[1632,1413],[1145,1510],[1516,320],[1699,572],[4,1350]],
    [[687,644],[1566,1609],[137,410],[471,875],[1009,411]],
    [[1388,1237],[715,108],[117,844],[1106,484],[1383,101]],
    [[3288,3302],[1819,1926],[2752,3253],[2833,3087],[3216,2340]],
    [[2195,1773],[2621,3131],[3365,2900],[1911,2009],[3117,2125]],
    [[2772,3170],[3213,1816],[2485,2573],[1734,3001],[2021,2825]],
    [[2123,2208],[2555,1875],[1994,2556],[3157,1848],[2914,2542]],
    [[2620,2680],[2656,2817],[2141,2492],[2002,2935],[2410,2702]],
    [[2247,2104],[2720,2922],[2377,3101],[2572,2182],[2178,2803]],
    [[3092,3075],[3276,2285],[2748,2469],[2036,3397],[2628,2386]],
    [[3327,3015],[2096,2421],[2334,3368],[2298,3207],[2332,2595]],
    [[2165,2076],[3054,2645],[2460,3347],[2794,2022],[1830,2781]]
]

G1701 = [
    [[503,1194],[500,1203],[1273,156],[1260,167],[1419,1420]],
    [[293,330],[302,333],[1368,397],[1369,402],[154,169]],
    [[42,1407],[573,1635],[257,791],[543,741],[1514,123]],
    [[240,1041],[530,184],[226,1494],[482,45],[693,1070]],
    [[485,834],[602,73],[198,29],[1652,316],[456,1073]],
    [[377,1250],[1287,282],[755,294],[1277,766],[951,287]],
    [[1872,2685],[2513,2638],[2131,3257],[2052,3326],[2351,2201]],
    [[2017,2269],[2098,2039],[3248,2603],[2712,3176],[1763,1737]],
    [[1769,2371],[3369,2766],[2659,1932],[2241,2334],[2580,2022]],
    [[2429,3358],[2910,2296],[2110,3314],[2370,3338],[1993,3141]],
    [[2166,2976],[1728,2809],[2266,1899],[2260,2382],[2546,2213]],
    [[3903,3744],[4750,4603],[4673,4406],[3810,3567],[4819,3970]],
    [[3693,4580],[4552,3733],[3918,3797],[4769,4652],[4404,3569]],
    [[3442,3957],[3973,4185],[3657,5041],[4793,4141],[4914,4373]],
    [[3640,3591],[4780,3584],[4476,4894],[3882,4295],[4093,3620]],
    [[3885,5084],[4002,4323],[3598,4279],[4202,3716],[4706,4473]],
    [[3777,3800],[4687,4532],[5005,3694],[4677,5016],[4351,4537]],
    [[5272,5235],[5913,5188],[6381,6657],[5452,5876],[5751,6451]],
    [[5417,6519],[5498,6289],[6648,5153],[5262,6576],[6013,5137]],
    [[5169,6621],[5919,6166],[5209,5332],[5641,6584],[5980,6272]],
    [[5829,5908],[6310,6546],[6360,6714],[5770,5888],[5393,5691]],
    [[5566,5526],[5128,5359],[5666,6149],[5660,6632],[5946,6463]]
]

G1191 = [
    [[57,1135],[62,1126],[341,1046],[356,1045],[133,122]],
    [[845,838],[1068,414],[1057,419],[721,149],[724,140]],
    [[139,228],[498,805],[709,424],[693,555],[1183,1136]],
    [[613,667],[1026,895],[175,638],[1079,951],[478,81]],
    [[919,990],[404,32],[3,1028],[1165,67],[522,172]],
    [[917,924],[570,222],[274,875],[643,165],[192,1188]],
    [[218,114],[1142,469],[1042,203],[908,249],[270,378]],
    [[166,366],[360,854],[1099,303],[518,1],[985,692]],
    [[1287,1405],[1378,1240],[1238,2369],[1959,1307],[1618,1974]],
    [[1767,2201],[1318,2078],[2289,1477],[2041,1260],[1571,1339]],
    [[1283,1602],[2302,1492],[2127,1298],[1616,1647],[1221,1539]],
    [[1253,1425],[1796,2031],[1723,1415],[2047,1441],[2245,2093]],
    [[1756,1573],[1676,1929],[2272,1639],[2311,1814],[1800,1969]],
    [[1355,1312],[1396,2184],[2072,1739],[1242,1775],[1557,1356]],
    [[1560,2112],[1589,1868],[1651,2098],[2279,2326],[1750,1522]]
]

POWERS629="""
0 32 162 202 52 108 356 406 252 306 458 549 483 776 822 916 883 599 634 734 689
1 34 200 160 102 48 450 338 310 416 252 547 491 624 589 825 785 734 688 920 870
6 24 162 202 52 116 394 432 376 248 290 733 694 642 578 543 489 836 775 917 875
7 32 158 202 52 108 396 314 440 258 346 737 582 541 830 768 484 681 632 923 874
26 32 150 214 52 98 308 244 444 418 354 544 481 839 782 723 694 645 583 918 869
27 32 230 154 112 72 346 434 240 428 292 736 818 629 595 786 489 687 539 922 877
28 34 164 196 60 110 354 446 250 408 308 690 773 884 919 482 819 540 724 577 633
29 34 156 200 62 112 296 240 448 426 338 546 484 769 869 836 922 578 675 645 720
32 28 144 194 54 118 342 434 262 428 288 545 484 779 823 921 886 578 642 735 692
33 26 148 204 58 114 350 396 244 294 464 742 827 637 584 873 483 912 532 674 785
38 32 166 194 48 112 294 242 440 424 336 742 817 631 590 880 486 915 551 693 773
39 26 164 196 60 114 288 250 378 452 388 636 833 779 483 866 916 585 529 680 742
58 28 212 168 138 50 386 328 432 248 346 546 491 624 580 919 884 830 778 733 687
59 26 164 192 70 102 302 244 442 416 348 544 494 644 598 923 869 828 777 733 687
60 24 164 210 50 118 318 264 380 446 394 551 500 786 672 641 826 591 741 925 868
61 34 146 210 48 112 310 248 472 408 366 741 912 625 581 874 484 819 788 679 546
64 54 2 142 212 148 302 260 406 336 472 546 483 674 742 589 645 931 864 827 776
65 58 8 132 194 162 278 444 402 340 308 547 483 678 724 589 635 864 934 788 830
70 28 192 164 102 70 390 332 432 250 340 647 730 868 501 929 530 817 780 594 680
71 28 158 202 54 96 338 430 246 316 476 693 727 821 913 495 532 886 596 774 636
90 34 146 234 48 140 306 240 386 352 464 550 480 775 869 723 674 587 930 644 820
91 34 164 216 50 138 292 248 386 342 478 690 784 727 914 495 586 533 865 839 644
92 30 148 202 60 104 368 326 274 448 384 694 915 878 837 484 779 721 636 581 548
93 26 150 192 56 112 446 346 306 408 260 549 486 791 676 634 821 595 733 915 878
96 32 146 214 52 102 394 354 290 248 472 541 491 739 681 646 581 831 784 918 866
97 32 208 144 118 54 394 440 376 246 288 547 496 839 773 885 932 624 578 678 721
102 28 154 206 68 96 400 450 370 252 302 693 740 819 914 487 546 865 599 768 646
103 30 204 152 118 50 296 244 386 346 474 690 773 730 831 493 578 549 632 919 887
122 26 156 196 66 116 306 262 434 412 356 741 580 528 833 783 481 679 626 920 875
123 34 186 194 76 116 384 334 448 246 350 545 492 779 874 734 680 591 930 643 829
124 28 166 212 50 114 396 352 296 254 466 588 735 486 680 638 550 833 787 933 875
125 34 192 188 138 50 292 258 434 430 356 787 576 536 881 731 674 483 925 628 825
138 28 154 200 62 102 376 314 282 444 392 640 590 546 485 721 691 819 779 933 874
139 34 160 200 62 108 368 330 274 444 388 596 821 491 672 643 769 726 537 928 866
140 28 204 152 118 54 290 246 456 428 364 540 484 818 778 885 917 631 591 690 743
141 30 146 196 48 116 296 246 382 444 388 688 726 643 587 493 528 927 884 825 773
144 32 156 214 54 110 298 242 450 428 336 742 585 534 923 771 487 688 878 824 624
145 32 158 202 48 112 338 452 244 420 306 597 790 495 685 647 930 535 880 821 722
150 32 158 198 48 112 308 258 386 340 466 547 489 790 865 740 675 593 928 636 834
151 32 148 204 58 114 348 318 248 446 394 643 593 549 484 743 678 831 776 925 876
170 34 148 212 62 102 432 330 404 358 242 547 482 824 688 629 922 864 597 769 723
171 24 150 230 52 140 304 248 370 446 390 545 490 935 674 630 776 729 867 835 580
172 34 158 198 52 108 388 330 452 242 358 885 740 774 835 926 532 599 646 497 675
173 24 158 212 54 118 294 250 446 420 344 544 497 786 876 743 691 577 922 632 837
176 50 12 152 114 226 392 334 434 246 336 543 501 834 725 775 636 676 578 922 887
177 26 160 214 68 96 364 326 274 432 404 550 484 691 831 582 770 737 644 924 887
182 32 158 202 60 100 290 258 372 436 404 544 483 633 594 824 769 725 684 914 875
183 26 152 204 70 112 388 330 434 248 348 742 916 776 686 641 487 597 876 829 543
202 28 150 214 68 96 298 244 438 428 336 782 576 532 871 836 922 486 685 647 735
203 34 146 196 68 96 430 444 364 282 290 831 773 868 694 643 918 548 482 588 731
204 32 208 144 118 54 308 256 422 378 466 733 819 635 593 786 484 694 537 920 876
205 34 150 230 48 140 310 240 438 412 356 743 596 544 930 781 483 681 886 823 638
208 28 204 152 118 54 298 244 396 354 476 543 490 924 881 727 692 830 786 633 599
209 32 222 158 100 84 300 254 452 418 354 787 872 833 935 732 674 483 577 538 642
214 26 166 222 56 132 288 246 392 338 478 544 491 771 733 914 646 594 873 816 691
215 34 152 208 66 98 384 448 382 246 302 540 499 778 878 829 916 597 695 630 735
234 32 154 206 64 114 370 328 272 446 390 787 589 536 681 634 827 480 736 914 869
235 24 164 210 58 110 304 240 404 358 462 551 486 681 864 583 915 820 778 644 734
236 28 194 186 128 60 386 328 450 240 356 598 787 494 685 644 918 539 880 821 735
237 34 160 206 48 116 292 246 382 444 392 551 481 680 930 591 780 741 880 818 641
240 30 202 158 104 60 398 312 452 258 352 928 626 826 534 885 783 739 599 677 481
241 52 12 128 214 150 290 240 404 354 472 596 625 487 537 819 773 731 690 928 864
246 32 162 202 60 110 308 256 384 354 466 549 500 625 598 923 878 834 784 727 687
247 30 208 144 110 58 310 252 402 352 464 685 591 546 864 485 777 740 923 640 826
256 28 200 156 98 70 342 404 244 302 468 549 481 818 788 725 690 640 595 927 876
257 28 162 202 68 110 308 252 436 414 358 932 641 822 529 876 791 729 590 688 499
262 52 12 128 202 158 304 254 452 418 354 828 682 632 585 541 916 882 483 785 743
263 24 146 200 58 114 356 322 254 448 384 932 826 625 578 735 695 864 549 786 487
282 30 194 166 104 60 350 388 252 294 464 548 490 821 685 624 927 883 592 782 741
283 30 144 212 64 110 302 258 442 416 352 693 598 546 876 495 787 731 914 628 836
284 32 144 232 70 122 300 260 446 414 358 684 592 539 869 499 782 721 920 645 826
285 34 146 210 48 112 306 248 434 412 348 735 918 633 578 874 491 820 780 677 547
288 30 166 218 52 140 402 434 360 256 296 540 485 834 933 724 691 884 587 783 637
289 32 238 146 108 76 452 314 406 354 252 880 720 629 578 920 546 829 778 495 693
294 24 150 200 58 110 322 266 402 336 476 542 499 778 877 834 923 588 680 628 723
295 54 4 140 202 158 264 394 436 306 338 599 682 501 728 542 627 913 869 828 784
314 24 162 208 50 118 324 282 362 440 400 593 828 484 913 870 782 735 548 693 643
315 30 166 194 48 116 336 446 246 430 304 739 829 639 584 790 491 686 534 933 880
316 30 164 214 64 96 302 252 364 450 394 543 502 916 829 887 789 726 641 672 596
317 52 10 134 200 156 284 406 438 302 352 589 679 485 724 542 632 934 870 828 789
320 24 150 214 50 104 298 248 376 446 390 548 480 638 595 729 695 922 870 819 784
321 54 2 142 204 148 292 246 384 350 466 646 596 533 483 782 829 681 736 912 875
326 24 152 202 54 110 290 250 402 340 476 684 786 874 923 501 824 535 734 581 639
327 24 214 150 116 52 452 422 366 334 256 591 780 501 821 731 674 529 646 928 872
346 30 164 206 64 96 320 264 400 346 470 742 928 642 595 887 483 825 788 684 530
347 34 210 170 140 48 388 330 434 250 344 734 925 778 834 884 487 585 628 675 551
348 26 148 202 48 116 474 358 290 416 280 551 496 686 917 579 788 721 874 837 624
349 28 150 214 62 116 376 318 286 452 384 543 496 638 581 883 779 742 925 684 822
352 28 166 198 62 108 304 248 444 410 358 735 818 865 935 780 486 694 544 593 643
353 50 18 130 204 152 310 254 400 356 456 544 485 877 734 775 633 682 920 588 831
358 26 164 192 58 114 336 454 246 422 304 595 770 498 673 646 915 551 880 836 741
359 24 152 208 58 114 294 260 454 424 336 737 830 646 588 776 481 693 535 935 880
378 24 148 202 50 114 372 400 272 302 462 739 916 780 821 884 490 597 642 675 529
379 24 172 212 90 98 394 332 432 244 338 688 598 533 870 493 783 727 914 647 824
380 26 164 196 66 108 296 256 432 430 338 691 782 864 918 503 836 531 741 598 637
381 32 168 208 86 106 404 318 454 254 352 742 581 541 692 639 491 919 864 830 774
394 32 156 196 66 106 346 440 252 424 306 692 735 835 930 501 529 881 578 778 647
395 34 198 158 104 64 412 442 378 272 290 545 491 777 865 736 691 591 922 636 824
396 24 200 160 102 70 386 436 372 248 294 732 592 538 683 630 481 927 883 825 782
397 24 160 200 54 118 404 450 362 262 304 686 771 868 921 486 836 550 733 587 643
400 32 160 192 70 102 298 260 436 420 350 594 776 483 914 730 679 549 864 839 629
401 30 212 144 98 70 288 256 374 454 390 829 593 532 691 630 776 720 482 923 873
406 28 166 198 56 98 332 268 396 354 466 736 591 533 818 870 489 932 634 691 791
407 54 22 122 208 152 302 240 390 356 460 590 727 483 781 868 539 646 921 680 822
426 24 160 224 70 126 308 240 366 434 406 543 490 645 595 877 785 743 926 678 820
427 28 166 212 62 102 294 248 376 434 406 686 828 781 737 484 630 585 550 931 884
428 30 146 238 64 128 450 316 386 344 252 739 592 545 834 790 482 687 632 923 885
429 34 146 210 52 116 310 244 386 356 456 546 489 686 865 579 924 832 788 641 742
432 30 148 212 70 108 384 326 442 248 352 693 631 818 551 496 769 735 594 929 886
433 28 144 212 62 106 294 242 384 344 472 737 832 639 582 874 488 931 530 681 791
438 32 210 154 112 48 448 318 392 346 254 735 599 549 830 876 490 925 632 678 787
439 28 154 210 50 96 328 272 396 350 466 644 722 873 496 927 528 839 775 598 678
458 28 146 234 60 128 400 318 440 254 346 789 836 686 867 595 930 480 544 646 731
459 28 158 222 68 120 304 246 470 418 368 550 485 772 876 827 918 578 692 633 721
460 30 166 218 48 140 336 446 246 430 308 547 482 833 682 633 918 872 577 772 732
461 24 166 218 52 140 294 248 434 424 336 829 771 872 683 646 931 546 497 585 722
464 34 212 168 126 62 288 254 400 346 474 597 773 490 685 632 935 544 879 830 732
465 24 146 200 54 118 346 332 240 438 398 693 625 780 542 483 935 586 868 823 738
470 28 144 236 58 134 308 242 432 418 354 686 780 645 589 499 822 532 742 920 881
471 30 164 196 60 118 288 242 382 452 388 838 589 544 678 636 785 734 489 927 872
490 30 158 202 60 100 306 240 386 356 460 735 917 638 584 882 490 828 781 693 544
491 28 164 214 62 102 290 248 376 442 402 540 482 935 693 640 769 735 881 838 584
492 52 0 140 210 146 294 248 444 412 338 541 489 734 768 836 580 635 679 929 879
493 26 152 204 64 118 374 320 276 454 390 543 496 741 924 881 583 834 791 673 632
496 34 158 212 52 108 454 312 400 342 254 547 491 676 867 593 922 816 774 638 721
497 24 154 206 52 102 308 252 436 418 354 691 783 740 818 492 586 534 629 916 887
502 30 144 194 68 100 288 248 400 338 474 878 584 547 839 928 778 726 641 483 681
503 26 164 192 64 118 398 312 452 258 346 687 624 832 551 501 778 737 584 925 882
512 34 160 200 48 98 354 434 262 412 300 741 822 647 598 868 485 927 535 692 770
513 24 212 148 102 70 308 240 362 442 402 547 492 878 829 777 922 695 627 594 736
518 26 166 208 68 96 384 352 296 250 474 546 482 680 927 598 785 743 885 823 636
519 32 166 208 50 114 338 406 246 296 472 542 483 781 876 740 693 594 917 628 839
538 24 176 198 94 98 294 262 386 336 472 685 586 549 867 485 768 728 926 643 832
539 28 164 206 66 106 294 254 466 420 368 685 783 740 919 498 598 530 864 839 641
540 26 164 192 54 100 350 450 250 412 300 739 685 875 924 542 490 831 777 580 630
541 30 148 204 70 116 436 336 308 422 250 551 490 728 679 636 592 834 785 926 879
544 32 146 210 48 106 352 392 252 310 462 876 729 787 822 923 533 592 637 488 694
545 32 144 208 54 110 304 250 432 414 350 734 589 546 687 641 487 920 876 827 790
550 34 146 210 60 100 436 330 396 350 250 735 593 538 834 772 491 672 633 919 866
551 30 164 196 60 118 360 330 274 440 400 549 482 923 679 625 776 742 864 820 593
570 28 158 202 48 116 390 324 446 244 356 641 734 783 499 921 551 586 876 822 685
571 28 150 238 56 132 300 244 370 446 390 545 500 742 919 878 580 825 780 690 637
572 28 144 194 66 106 356 322 258 432 400 687 931 634 588 497 774 741 868 824 529
573 26 148 204 54 104 336 440 256 426 290 743 595 533 672 628 482 925 867 837 788
576 26 214 150 116 48 436 386 382 294 240 684 743 832 783 490 536 637 585 919 869
577 52 12 128 194 166 308 258 396 358 458 544 480 740 775 834 581 634 673 935 885
582 24 166 208 62 102 380 322 278 444 388 541 496 683 918 593 782 728 886 835 639
583 24 164 220 50 142 438 398 372 308 244 684 777 870 931 490 820 548 721 587 629
602 34 144 212 50 100 350 312 260 438 406 542 498 687 920 587 781 730 871 832 624
603 30 152 204 64 110 292 240 452 430 342 737 683 876 933 546 484 838 776 590 637
604 32 154 196 50 114 346 328 248 446 390 691 578 545 825 495 928 872 625 780 731
605 26 144 198 56 112 340 404 240 290 478 636 722 883 489 915 532 834 785 587 694
608 30 166 204 68 100 310 256 360 450 386 685 876 630 597 485 931 839 783 536 736
609 26 160 200 70 102 310 246 360 436 404 547 480 634 592 779 918 689 865 824 729
614 24 166 198 64 110 304 260 432 418 354 550 494 822 777 880 932 636 595 685 725
615 34 206 150 100 60 358 404 240 290 460 544 495 786 734 923 632 593 871 837 694
634 24 158 202 66 116 442 332 388 350 246 550 495 873 731 920 637 832 785 594 684
635 24 198 166 104 64 300 258 404 358 458 598 770 501 821 728 688 543 625 923 876
636 26 202 186 124 60 416 326 442 270 340 541 490 689 878 595 920 825 768 627 736
637 30 166 218 52 132 384 330 442 248 338 693 628 835 529 480 786 737 578 923 884
650 28 166 212 50 114 324 272 448 414 350 642 592 543 499 924 778 743 884 818 681
651 30 148 228 62 130 384 334 438 242 340 695 737 828 770 483 549 628 577 920 886
652 32 166 222 48 136 348 438 262 410 296 737 827 885 676 644 480 930 547 589 782
653 30 154 192 68 100 336 330 242 448 392 646 577 533 482 724 693 828 788 935 871
656 28 158 198 58 96 356 314 262 436 396 639 826 785 488 866 924 580 537 685 739
657 26 162 202 68 96 350 444 248 412 294 784 866 827 690 645 931 502 591 545 721
662 30 152 204 52 106 384 326 438 260 340 781 576 546 873 737 691 490 914 640 824
663 34 150 206 48 112 288 254 438 430 352 694 775 734 920 496 579 551 885 829 642
682 30 152 194 48 112 326 274 450 408 356 739 672 627 590 529 490 832 786 933 875
683 26 166 198 52 108 358 384 256 290 464 545 496 835 783 870 921 638 586 692 743
684 24 152 208 58 114 346 392 256 302 468 695 739 933 865 502 548 819 786 636 578
685 28 166 198 50 96 324 272 400 354 466 877 725 624 592 927 536 837 778 494 683
688 26 200 160 106 66 392 330 434 250 340 833 774 632 580 878 934 543 493 683 727
689 26 162 212 52 108 382 316 276 450 386 549 485 646 579 769 916 684 870 824 731
694 28 166 198 62 116 410 328 432 286 342 644 588 534 503 928 782 735 886 823 673
695 26 154 196 60 104 296 252 388 346 474 693 791 624 590 483 820 534 730 925 883
714 30 160 214 48 116 306 262 410 380 456 780 832 884 741 922 625 485 542 595 687
715 28 162 194 58 104 294 248 372 454 386 547 483 880 822 731 692 921 629 598 782
716 28 158 198 56 106 338 324 248 438 406 549 500 877 820 790 917 672 643 579 731
717 34 144 236 62 126 306 256 440 408 338 639 592 540 497 922 779 739 872 830 690
720 26 144 212 54 118 296 262 386 352 474 541 494 635 597 929 864 836 787 738 676
721 30 158 202 48 116 350 392 252 294 460 544 485 788 743 926 643 588 865 837 682
726 26 150 214 64 96 344 450 242 430 304 694 723 916 878 486 535 817 780 635 584
727 34 210 146 116 52 392 330 434 244 346 784 631 838 539 884 930 494 579 673 725
746 26 160 200 60 114 374 316 276 438 406 693 637 886 533 486 920 820 770 583 720
747 24 164 214 50 114 318 268 372 442 398 543 489 634 582 828 770 733 680 917 868
748 26 162 208 68 96 296 244 444 426 346 686 735 924 887 493 534 836 787 634 580
749 30 148 212 58 96 334 282 434 408 352 548 480 835 675 629 935 874 578 786 733
752 24 158 202 68 114 314 286 438 424 336 637 596 545 501 923 768 735 883 820 686
753 28 202 162 104 60 308 254 390 340 466 686 599 543 877 480 785 727 928 632 837
758 48 10 134 212 148 280 410 440 318 358 838 645 740 543 791 582 686 481 929 871
759 30 164 216 50 142 288 250 436 426 338 737 839 878 691 627 488 918 540 586 777
768 24 150 214 68 110 434 384 380 310 246 551 495 776 871 826 924 589 693 642 734
769 28 156 214 50 114 300 260 388 350 466 741 694 774 919 530 488 587 879 821 628
774 34 148 212 48 98 350 320 256 450 394 546 482 934 816 880 771 725 644 685 585
775 24 158 198 68 118 304 252 392 358 458 549 494 647 598 928 869 823 780 733 680
794 32 166 208 54 110 380 322 282 432 400 790 743 645 591 884 535 493 930 674 816
795 30 158 208 68 96 354 320 252 454 386 548 496 641 598 735 681 926 883 822 779
796 28 154 210 56 108 308 240 362 454 390 691 886 644 592 492 914 822 783 537 743
797 26 152 204 70 102 446 316 390 344 252 542 489 822 788 735 689 637 598 935 871
800 34 162 204 56 112 350 442 258 408 304 599 783 485 823 730 674 534 637 912 868
801 24 160 200 50 114 394 432 376 246 296 692 775 720 922 497 580 551 866 834 639
806 26 152 198 60 100 296 240 400 342 470 829 779 639 593 729 694 546 487 920 866
807 30 166 218 48 140 392 334 434 244 342 694 773 720 913 501 578 544 871 836 647
826 34 150 206 68 100 432 334 404 354 242 743 919 881 674 636 483 817 777 584 532
827 32 158 202 60 100 300 250 402 340 458 740 684 774 839 537 481 591 638 929 880
828 28 150 214 68 96 308 262 390 340 458 695 631 821 530 484 771 728 597 930 874
829 30 166 212 64 96 296 246 382 436 396 598 743 485 687 640 548 822 780 919 878
832 32 208 144 114 58 394 440 376 240 294 687 743 837 917 486 530 884 580 781 624
833 32 166 194 54 96 386 332 432 258 346 735 935 625 588 868 490 822 775 686 548
838 58 16 144 98 234 344 322 244 438 398 540 485 781 724 835 642 596 681 914 874
839 28 152 228 70 126 444 392 362 294 262 740 592 535 825 781 480 694 638 929 887
858 32 156 214 54 110 346 328 248 438 398 547 494 627 592 826 789 737 690 920 887
859 24 164 196 50 114 400 322 450 260 350 543 489 778 864 822 929 592 673 644 734
860 32 148 204 58 114 300 248 366 446 394 542 488 786 694 640 823 593 733 923 879
861 28 166 198 62 108 294 254 442 428 336 690 742 935 869 483 540 837 770 640 595
864 26 148 228 66 130 398 438 368 252 292 589 778 499 833 876 930 542 644 676 729
865 24 202 162 104 64 404 446 366 262 304 934 628 835 536 876 781 737 587 678 489
870 34 162 194 56 112 302 260 384 342 460 876 733 630 598 929 532 831 787 501 680
871 58 14 126 208 152 340 442 248 422 294 551 497 675 818 583 885 916 642 728 790
890 26 188 196 90 106 296 256 374 450 394 598 736 485 925 873 531 816 774 680 635
891 30 158 202 60 104 292 262 452 422 342 734 692 645 598 531 487 834 768 928 887
892 34 148 212 66 98 406 320 444 254 352 545 482 693 871 596 912 817 772 647 738
893 26 160 192 56 106 302 262 390 348 464 639 720 781 482 932 534 592 886 825 677
906 28 154 234 60 128 294 248 396 350 472 644 588 535 498 921 773 735 886 832 685
907 32 148 204 58 114 294 262 372 448 392 689 643 783 528 490 935 582 884 837 734
908 34 144 208 54 104 306 262 434 412 356 599 772 490 675 626 924 541 883 834 725
909 30 166 194 52 108 454 390 368 292 252 692 720 790 868 486 537 587 915 637 821
912 24 166 194 56 102 294 262 386 336 476 695 819 917 886 486 781 734 548 631 580
913 30 160 200 58 96 360 326 274 440 400 790 580 551 693 644 829 487 723 917 864
918 28 150 192 50 118 370 398 270 288 472 928 827 691 876 578 790 735 534 629 481
919 50 6 142 200 156 306 244 444 428 358 835 599 530 741 880 644 918 481 672 773
938 26 164 196 66 108 316 272 396 338 474 544 497 837 694 644 930 879 577 775 720
939 28 146 210 56 106 342 324 244 434 406 541 489 634 583 875 783 740 930 686 821
940 28 146 234 56 132 304 242 384 358 462 742 820 627 599 871 482 924 529 678 777
941 32 146 192 70 102 318 272 376 434 406 642 587 533 490 876 919 831 788 673 734
944 58 0 136 210 146 278 424 454 324 344 597 687 484 824 546 869 925 636 730 779
945 32 156 206 58 114 400 446 366 248 300 735 928 869 690 646 491 817 788 597 540
950 28 144 194 70 102 348 318 254 452 388 544 495 638 576 823 776 726 693 923 886
951 30 154 206 64 96 310 260 432 412 338 739 596 537 913 783 491 690 876 833 640
970 26 164 196 58 96 292 250 374 440 396 544 481 689 831 583 786 741 624 914 872
971 32 162 194 64 96 290 258 372 436 404 540 489 881 826 735 686 925 642 595 779
972 28 214 146 116 48 300 258 448 418 350 686 875 836 918 490 781 735 580 533 643
973 30 146 196 60 104 334 270 446 416 352 783 645 822 550 866 924 485 599 679 728
976 32 144 202 62 102 380 432 280 414 302 646 834 877 488 928 775 731 542 579 672
977 24 146 196 54 118 324 282 362 440 400 688 581 550 774 499 913 645 867 816 740
982 26 150 214 64 104 350 392 256 294 456 786 883 826 693 625 915 500 590 551 736
983 34 196 164 98 66 292 248 438 422 346 932 878 823 678 627 777 737 599 550 480
1002 26 148 198 68 96 296 252 388 338 474 734 576 535 680 639 491 925 886 822 785
1003 26 144 236 58 138 288 260 378 442 398 544 493 638 588 869 776 739 922 695 837
1004 32 160 206 54 118 332 286 362 432 400 689 880 633 578 486 912 824 779 529 735
1005 24 166 194 66 112 328 264 452 418 354 645 582 542 497 913 772 742 876 839 692
1008 26 160 200 66 108 302 250 450 412 356 638 741 887 497 925 535 820 788 594 672
1009 30 158 208 60 104 296 242 378 432 400 551 493 640 586 828 788 734 681 931 869
1014 34 164 196 66 108 302 258 442 416 348 736 923 783 836 882 480 598 626 691 549
1015 28 146 214 66 116 308 254 370 432 400 551 501 915 676 642 788 721 878 833 588
1024 30 180 200 82 110 398 312 442 260 340 592 778 493 695 644 917 543 882 818 739
1025 26 160 192 58 114 384 326 448 250 354 596 783 492 688 641 913 534 878 825 739
1030 30 204 152 118 50 288 248 442 422 342 926 729 676 887 583 540 829 771 634 498
1031 32 154 210 60 110 404 318 454 240 352 742 920 638 587 865 487 828 774 681 531
1050 26 156 220 58 138 398 312 442 256 344 790 589 543 732 923 640 485 870 830 691
1051 26 200 160 102 70 384 334 438 244 338 789 866 821 923 726 691 502 589 532 639
1052 24 160 200 50 114 304 262 438 410 336 545 486 673 879 587 920 835 778 626 724
1053 24 214 170 136 56 308 256 450 410 358 736 586 543 684 641 481 920 870 830 777
1056 26 166 198 48 112 302 258 396 356 460 781 590 532 816 920 887 483 631 741 689
1057 24 148 212 54 110 298 258 380 432 400 550 492 683 829 596 774 734 643 927 869
1062 28 164 210 70 98 356 318 254 448 384 543 496 630 597 787 922 673 878 839 737
1063 28 192 164 106 62 442 332 388 336 246 782 835 624 582 932 877 483 539 742 681
1082 26 152 204 70 102 436 396 382 306 242 836 772 879 685 634 931 545 501 576 734
1083 30 152 204 58 110 306 248 386 348 460 541 501 768 740 930 628 599 881 830 679
1084 32 150 214 60 100 394 432 376 246 296 741 915 864 691 646 484 817 788 593 539
1085 30 166 218 48 136 432 400 378 310 242 690 728 933 881 482 540 829 791 628 591
1088 28 154 200 66 98 372 322 282 436 404 551 489 688 818 584 785 733 624 927 870
1089 28 146 214 66 108 342 394 254 292 476 543 482 825 929 742 678 887 588 787 637
1094 30 154 206 56 108 288 258 386 356 478 593 777 484 818 720 680 541 630 927 875
1095 30 156 200 52 98 450 312 404 338 262 687 774 720 839 487 596 550 641 914 868
1114 32 150 206 64 96 438 324 388 338 248 548 483 834 770 883 913 624 586 695 736
1115 24 152 194 54 118 318 272 372 434 406 543 492 626 580 826 788 725 690 925 873
1116 26 166 208 48 116 358 386 258 300 460 550 480 818 779 882 928 645 591 691 737
1117 24 158 212 58 114 298 242 402 340 476 685 881 826 918 487 776 729 590 528 628
1120 32 162 202 52 108 304 258 386 336 466 551 483 820 690 629 919 873 588 778 722
1121 32 160 192 54 110 300 260 450 418 350 686 594 532 874 492 788 727 915 647 825
1126 24 166 198 68 100 352 454 246 410 296 734 579 541 824 790 486 672 628 923 871
1127 30 148 202 60 104 296 244 444 422 346 742 688 771 828 537 486 577 647 931 866
1146 34 146 234 60 128 384 452 382 246 302 690 887 821 932 496 780 722 589 543 633
1147 28 166 194 66 116 300 254 366 440 400 549 503 629 595 742 690 932 880 819 770
1148 26 156 210 56 112 432 340 308 430 242 549 500 875 821 772 930 694 643 589 732
1149 28 156 224 54 142 400 318 440 262 338 549 480 823 680 638 917 875 594 771 730
1162 28 168 212 94 98 396 436 370 258 290 546 494 933 865 730 692 819 787 636 599
1163 28 166 198 62 108 352 432 260 410 306 638 588 538 483 932 774 721 869 820 681
1164 24 150 214 64 110 290 240 376 450 394 543 485 865 832 787 923 682 626 584 726
1165 34 172 212 78 110 292 258 434 430 348 740 580 531 914 773 489 685 864 839 631
1168 34 152 204 52 102 312 280 392 338 474 691 791 724 924 481 578 531 885 834 634
1169 34 206 150 112 48 296 246 398 348 478 879 820 635 596 921 780 733 542 499 689
1174 28 158 202 48 102 338 438 262 428 292 541 491 825 684 632 917 882 592 787 730
1175 30 166 208 56 108 306 254 394 348 464 734 577 528 837 868 491 918 634 680 785
1194 30 160 206 60 104 306 242 406 356 460 733 684 640 593 543 489 824 782 931 875
1195 28 154 192 66 98 294 250 398 336 476 930 741 684 871 584 541 821 772 646 491
1196 34 160 200 66 98 292 254 396 342 478 788 597 542 829 915 882 485 636 724 691
1197 34 162 194 56 112 302 256 392 342 456 589 770 500 689 639 916 550 887 816 741
1200 24 162 202 52 116 304 258 442 410 336 695 732 831 925 496 530 886 583 786 632
1201 34 194 162 104 64 398 312 452 256 358 643 827 874 496 932 770 720 546 591 677
1206 32 150 192 50 118 300 254 366 436 404 543 502 633 587 871 780 726 928 686 817
1207 24 184 200 94 102 308 244 370 450 386 593 731 487 926 867 537 817 790 678 624
1226 24 196 164 98 66 308 254 400 358 462 543 484 835 777 740 678 635 586 929 878
1227 28 166 198 48 98 346 328 248 434 402 591 817 491 672 632 784 737 547 933 874
1228 28 152 204 58 110 352 406 242 288 462 733 583 530 821 875 484 927 632 684 777
1229 28 166 212 50 114 322 282 458 428 360 544 497 646 579 933 883 830 774 743 673
1232 30 146 238 56 132 358 452 244 408 294 738 584 532 827 871 483 933 634 686 768
1233 26 190 198 76 116 398 452 360 256 310 594 773 499 932 729 683 544 877 816 634
1238 26 144 202 64 104 330 276 364 446 394 542 486 692 934 587 781 725 868 819 643
1239 34 146 192 68 100 302 262 438 408 352 548 493 633 581 934 864 834 770 736 683
1258 30 148 236 62 130 440 400 378 310 242 545 489 912 878 724 680 823 781 627 582
1259 28 166 198 48 116 438 406 372 304 248 780 887 819 926 738 676 501 595 548 634
1260 24 198 166 104 64 404 318 478 254 372 733 832 636 578 773 489 680 543 930 875
1261 24 152 202 66 98 324 284 388 350 462 742 816 878 929 775 483 685 534 599 628
1264 54 10 134 208 144 302 240 452 424 354 596 933 485 832 730 690 865 631 768 542
1265 30 166 194 48 116 310 256 446 416 348 545 494 882 724 921 625 828 775 587 692
1270 24 162 212 70 98 314 286 438 428 336 935 873 826 675 632 775 732 590 532 486
1271 34 162 194 52 108 288 248 466 422 366 595 789 497 819 868 923 529 642 694 722
1280 24 146 214 68 114 308 252 436 418 350 546 482 787 881 733 688 591 922 633 839
1281 32 146 214 52 102 448 344 300 418 254 690 816 782 742 500 631 587 541 915 869
1286 24 154 210 56 112 294 254 372 448 392 645 827 769 484 720 680 591 538 929 866
1287 24 160 206 70 102 332 264 448 414 350 781 641 837 546 887 927 480 580 679 740
1306 30 144 208 70 116 354 316 252 454 386 547 485 771 688 645 826 588 738 926 887
1307 32 210 154 112 48 300 256 454 414 350 547 503 829 922 724 692 867 576 777 641
1308 26 204 152 118 54 326 280 454 416 348 684 589 533 872 503 783 724 919 645 818
1309 26 156 224 70 126 292 258 452 422 346 542 500 880 732 913 634 835 777 599 689
1312 24 150 214 68 110 308 256 384 358 458 588 777 481 918 731 677 544 866 824 639
1313 28 154 210 50 104 304 254 370 444 392 544 490 782 677 647 825 591 733 918 871
1318 30 158 212 48 112 296 246 382 436 396 549 488 637 588 818 773 736 690 935 879
1319 54 14 130 192 160 288 244 394 338 474 589 642 490 537 770 935 679 869 836 735
1338 28 156 214 66 98 366 324 272 434 406 547 481 636 593 879 779 741 926 690 826
1339 30 166 204 68 100 330 280 368 442 398 546 503 640 598 733 679 932 879 818 768
1340 32 156 210 70 98 304 252 392 350 466 542 492 835 925 724 693 886 587 776 641
1341 32 160 192 66 106 300 242 440 418 354 543 498 782 886 732 693 587 928 631 821
1344 28 162 204 58 110 304 254 366 432 404 543 488 643 597 828 785 736 682 913 878
1345 28 154 192 54 110 298 244 372 434 402 688 589 528 839 500 917 878 630 775 729
1350 28 154 192 66 98 308 262 366 436 396 548 495 630 599 789 916 674 864 833 721
1351 26 154 200 64 96 292 246 382 440 396 692 826 871 783 480 935 628 542 582 733
1370 24 200 184 130 62 390 456 376 248 322 924 829 675 884 587 772 734 550 633 485
1371 28 156 224 70 122 308 240 370 438 398 640 593 538 487 722 681 817 768 930 872
1372 28 154 206 56 108 308 240 362 454 390 545 493 636 583 789 920 676 882 830 735
1373 26 144 212 64 118 288 256 416 370 470 548 493 837 780 882 926 647 581 676 730
1376 28 154 206 60 104 394 324 440 244 342 781 598 537 872 732 695 486 919 641 820
1377 32 150 192 62 106 394 440 376 242 306 734 596 546 825 868 483 913 636 683 785
1382 24 166 194 54 100 300 262 362 448 392 787 728 630 581 885 544 482 934 684 817
1383 24 194 162 116 52 294 260 398 336 472 545 494 820 924 731 690 874 589 787 639
1402 34 162 212 48 112 296 244 396 346 470 639 736 782 488 923 535 594 885 828 694
1403 30 144 208 56 98 360 326 274 440 400 543 488 736 917 877 586 828 782 683 633
1404 32 162 194 52 108 300 260 446 414 358 597 772 492 691 632 913 545 879 827 722
1405 24 146 210 64 104 396 318 460 262 362 738 584 545 693 631 482 922 868 817 768
1418 32 160 214 62 102 352 322 258 432 404 691 924 638 584 490 771 725 870 827 537
1419 24 158 198 56 112 348 434 262 414 292 832 778 631 596 721 686 551 498 927 876
1420 26 202 162 100 60 406 320 448 258 348 930 597 551 865 819 770 739 682 644 484
1421 24 150 214 64 104 396 314 440 258 346 694 820 919 876 491 771 740 533 633 577
1424 48 22 122 208 152 452 394 364 294 254 550 498 927 743 788 645 679 866 832 576
1425 48 14 154 116 220 404 314 478 256 378 591 912 488 874 734 688 829 779 642 535
1430 32 156 214 54 110 380 432 280 414 310 736 599 550 828 877 489 918 626 691 783
1431 26 150 238 52 132 292 262 438 422 356 932 778 720 687 638 595 546 877 832 491
1450 24 158 226 56 136 394 450 380 244 300 686 595 537 879 500 778 737 928 635 834
1451 30 202 158 96 68 296 240 438 430 338 931 771 742 678 644 592 542 875 821 481
1452 30 148 202 48 116 344 330 250 436 396 640 582 549 485 723 686 816 769 932 883
1453 30 164 192 70 112 378 434 286 408 304 734 675 636 599 549 487 834 790 932 868
1456 28 162 202 68 110 332 268 396 358 458 643 738 791 496 917 531 588 884 825 685
1457 26 156 196 68 114 312 274 378 436 404 545 490 928 816 871 776 734 625 678 585
1462 24 160 224 66 122 300 250 392 354 458 545 502 923 867 739 672 832 786 638 589
1463 32 150 214 48 112 290 260 432 424 354 551 498 639 588 919 877 826 785 728 686
1482 26 156 196 54 118 384 334 448 242 354 549 485 644 582 922 865 827 768 724 691
1483 32 156 206 54 118 314 282 442 420 344 687 731 776 874 496 549 594 929 643 830
1484 30 158 226 56 132 406 312 472 260 378 738 686 779 819 541 490 592 643 921 869
1485 34 162 218 48 140 388 334 444 246 350 690 588 532 885 500 775 734 929 625 839
1488 30 152 208 48 106 302 258 442 416 348 540 501 770 743 913 632 595 869 819 688
1489 28 162 202 50 104 290 262 390 340 468 685 723 791 886 487 537 576 929 626 834
1494 30 164 220 50 142 310 256 446 416 348 785 828 639 585 913 872 494 534 727 688
1495 32 160 192 54 110 290 246 460 428 360 684 787 729 922 503 581 530 870 831 644
1514 24 186 202 92 100 290 256 406 336 476 642 820 886 487 912 770 731 531 577 689
1515 28 200 156 106 62 346 388 242 296 468 638 730 783 498 928 539 585 871 833 672
1516 24 146 196 54 118 372 392 280 310 462 548 502 837 695 631 916 870 581 780 721
1517 32 158 208 54 118 314 282 442 428 340 733 672 627 587 535 484 833 777 920 882
1520 24 148 194 66 106 298 254 390 336 472 931 778 721 688 626 582 543 881 839 489
1521 24 166 198 50 100 294 262 386 336 476 786 629 827 530 739 675 496 598 913 876
1526 26 180 196 82 114 454 386 368 288 256 740 816 887 688 626 485 918 538 585 769
1527 26 166 208 48 116 440 418 374 312 256 546 480 628 595 925 866 819 779 730 677
1536 32 154 196 62 102 308 252 436 418 350 784 821 637 594 912 886 482 536 723 693
1537 30 166 194 48 112 388 452 378 242 310 641 597 546 496 914 790 721 875 835 687
1542 32 158 202 54 100 298 242 402 340 468 882 578 540 833 919 771 724 646 489 695
1543 24 160 200 58 114 304 254 442 414 336 544 490 788 741 914 647 591 883 821 690
1562 26 202 162 96 64 310 258 452 408 352 544 494 837 771 881 931 630 584 672 721
1563 30 160 192 58 104 310 258 434 408 356 740 578 547 682 630 489 916 876 831 791
1564 26 160 214 48 116 350 320 256 454 390 786 672 645 593 550 914 496 872 831 733
1565 28 146 214 68 96 356 434 262 414 292 735 682 631 581 536 486 825 791 914 880
1568 32 146 192 58 114 356 322 258 436 396 786 923 631 593 724 675 494 865 838 548
1569 24 146 210 68 118 304 260 384 354 466 546 489 638 599 931 874 836 784 733 675
1574 28 158 198 56 106 304 258 362 440 396 544 495 637 576 788 917 678 873 823 743
1575 26 162 212 60 100 306 260 360 434 406 685 740 880 821 494 528 935 646 597 774
1594 30 176 204 86 106 398 312 452 258 352 927 835 678 864 578 779 733 550 641 489
1595 34 198 182 128 64 384 442 378 242 296 786 633 823 529 879 929 496 598 674 731
1596 24 202 182 128 64 290 246 436 428 336 830 786 624 583 886 933 531 497 673 731
1597 30 160 192 68 118 292 252 392 338 474 743 831 882 686 625 490 932 544 583 780
1600 26 144 202 68 100 306 256 360 434 406 550 500 866 676 629 771 738 912 597 829
1601 24 146 210 64 104 396 318 436 262 338 743 824 646 589 789 483 684 544 917 878
1606 30 156 196 56 106 350 312 256 454 390 642 818 791 481 869 928 598 535 684 723
1607 34 148 204 54 110 288 254 452 430 342 546 483 638 596 933 876 835 781 725 676
1626 32 170 214 88 96 390 332 446 244 348 644 725 886 499 928 546 829 780 579 681
1627 24 160 210 50 118 376 314 286 452 384 641 595 531 489 865 935 836 786 684 736
1628 30 196 156 98 70 292 248 386 346 474 878 721 768 826 923 548 593 631 495 690
1629 34 158 222 48 140 306 256 384 338 464 542 480 771 839 934 885 593 642 736 679
1632 52 8 132 210 146 300 254 400 346 474 783 686 912 740 535 630 501 881 820 577
1633 34 152 194 60 100 392 438 382 244 300 686 585 534 872 497 780 727 927 637 820
1638 52 10 138 200 156 280 404 446 298 354 540 488 922 743 834 628 871 686 771 593
1639 52 0 140 198 166 294 244 444 416 346 540 489 680 734 598 642 929 871 827 771
1658 34 152 208 54 110 330 268 452 408 346 546 493 785 835 927 880 585 646 722 683
1659 34 150 230 68 120 354 440 252 412 290 690 737 913 880 489 531 824 778 624 583
1660 30 146 192 68 100 302 262 438 416 348 737 675 789 923 550 480 590 883 820 630
1661 26 144 208 66 106 336 446 250 426 308 544 503 822 787 733 680 636 591 929 873
1674 52 6 134 200 156 274 392 462 300 364 829 630 682 530 588 917 879 489 791 739
1675 30 144 208 56 106 326 282 442 412 356 689 779 879 914 493 816 550 736 585 632
1676 34 144 208 54 104 336 330 250 436 404 550 500 684 931 579 785 729 868 827 625
1677 24 176 208 90 106 308 262 386 336 462 690 887 828 920 494 771 741 580 541 641
1680 26 204 152 114 58 288 250 436 426 338 551 482 687 864 598 918 821 775 645 736
1681 28 144 212 70 102 356 434 262 414 288 547 482 774 819 912 875 585 646 728 689
1686 28 164 192 50 118 390 332 432 242 340 693 771 731 913 499 580 546 864 833 644
1687 26 166 198 56 112 310 260 388 338 456 592 781 500 934 734 691 537 869 828 627
1706 50 20 144 118 222 388 434 378 250 288 636 772 677 491 584 930 541 867 830 741
1707 28 152 228 66 122 290 248 444 424 354 590 789 502 931 726 692 532 875 833 639
1708 34 158 204 52 116 330 276 364 446 394 637 839 777 483 870 912 586 530 676 739
1709 34 146 234 48 140 288 254 476 426 370 636 592 548 483 919 791 729 886 834 686
1712 34 156 196 62 102 344 390 254 304 478 738 682 787 924 549 482 599 884 820 639
1713 30 156 200 52 106 430 444 364 282 290 783 865 837 683 631 924 500 581 550 724
1718 50 16 144 114 226 398 448 360 258 308 831 786 733 679 647 588 538 484 920 866
1719 30 194 166 112 48 292 260 374 454 390 690 831 647 598 489 928 871 530 785 733
1738 30 154 206 56 108 306 250 364 444 392 549 503 637 590 816 783 730 691 918 880
1739 34 164 216 54 134 292 250 440 422 342 924 770 874 679 640 825 551 725 591 498
1740 28 166 194 54 96 322 266 474 424 368 589 780 483 689 630 916 536 887 835 729
1741 32 150 214 60 100 304 254 390 344 466 548 489 875 742 913 638 833 786 592 684
1744 24 158 198 64 118 298 246 398 344 468 543 503 830 912 742 685 871 582 788 641
1745 32 158 198 52 106 424 314 450 276 344 737 839 632 578 885 481 922 540 676 783
1750 28 204 152 110 58 386 432 376 246 296 838 776 630 587 721 688 545 495 921 876
1751 34 158 204 56 112 288 256 392 342 470 738 927 789 694 643 482 587 864 832 541
1770 34 212 172 138 50 288 246 440 430 338 733 823 629 590 791 488 690 538 915 885
1771 34 152 204 54 100 334 266 474 408 376 551 487 785 720 921 634 590 882 819 692
1772 30 156 196 68 118 302 262 390 356 460 593 781 487 680 635 921 532 864 818 742
1773 32 158 204 66 106 418 436 380 282 290 640 598 541 499 914 777 740 882 827 687
1776 34 158 204 64 104 392 434 382 252 292 830 789 629 595 886 928 528 500 675 733
1777 28 152 202 50 114 294 254 394 344 472 735 587 528 837 872 487 930 634 686 784
1782 24 148 202 66 98 304 254 370 440 396 932 684 630 589 531 773 724 883 838 489
1783 48 4 140 202 162 300 262 400 342 470 790 912 641 597 829 867 491 676 739 536
1792 32 154 210 50 96 290 258 394 340 476 590 786 496 687 635 922 535 872 829 720
1793 28 156 210 50 118 308 244 396 358 458 927 777 638 583 874 827 540 726 673 484
1798 32 150 214 60 110 346 324 248 450 386 878 826 776 679 624 918 599 541 484 723
1799 32 162 204 70 98 404 446 370 244 300 545 486 769 830 935 873 584 631 730 675
1818 34 160 192 54 104 330 280 368 442 398 692 867 640 581 486 926 825 769 540 743
1819 26 160 192 54 104 306 254 442 408 352 692 784 630 583 503 825 528 742 913 881
1820 58 18 122 200 160 398 452 364 262 300 595 630 480 543 721 689 934 875 818 784
1821 34 150 192 64 104 354 434 262 412 308 732 922 640 577 872 485 839 783 674 549
1824 32 146 214 48 102 400 322 446 248 348 734 924 779 693 625 486 598 869 824 544
1825 30 160 200 60 110 288 242 382 448 392 592 739 482 681 624 533 822 769 915 884
1830 32 156 196 58 114 396 318 454 254 356 545 492 775 721 921 632 590 879 826 688
1831 30 156 224 58 134 354 406 256 300 464 734 584 551 837 773 490 678 631 927 880
1850 34 144 212 64 114 354 446 250 416 304 690 742 820 785 483 541 644 588 921 887
1851 26 150 192 64 104 288 256 392 338 478 924 595 542 873 817 783 731 682 644 486
1852 24 158 198 64 118 308 252 388 354 458 549 483 790 865 736 690 590 923 644 835
1853 58 18 122 196 156 392 438 382 242 288 642 835 923 483 733 689 866 528 790 584
1856 32 166 198 64 96 298 256 440 420 350 551 496 789 728 915 637 581 882 828 694
1857 34 174 206 84 100 306 262 404 348 460 734 933 635 592 879 486 816 776 673 545
1862 26 234 154 116 72 388 434 378 240 298 543 489 776 877 818 924 592 678 629 743
1863 26 148 212 66 106 354 398 256 300 464 645 599 535 496 920 790 723 865 816 689
1882 34 162 204 68 100 326 280 368 442 402 590 731 480 678 640 541 835 788 934 879
1883 30 212 172 142 50 306 262 396 356 460 541 487 694 880 590 917 824 774 624 741
1884 28 156 206 58 114 324 284 388 354 458 543 494 828 791 739 685 630 580 922 885
1885 24 152 232 62 130 308 258 396 358 458 736 932 626 594 881 489 817 768 675 547
1888 32 214 150 108 52 428 450 362 276 310 790 597 539 823 926 884 485 625 735 678
1889 26 154 210 64 104 392 438 382 240 290 732 831 641 578 791 488 693 529 916 871
1894 28 150 214 68 110 396 314 450 260 340 591 774 481 679 647 924 542 881 838 740
1895 54 14 130 208 152 406 312 448 260 354 540 487 676 737 594 638 935 867 817 778
1914 34 184 192 74 114 336 454 242 426 308 689 770 632 594 490 825 551 723 919 865
1915 30 164 220 70 122 310 244 438 408 356 691 576 530 880 488 774 731 934 625 819
1916 28 162 194 60 118 386 328 464 250 378 549 488 917 871 724 672 822 771 647 589
1917 30 148 204 56 98 306 252 364 446 394 549 487 782 684 647 831 580 730 920 870
1930 32 148 194 66 106 318 278 394 336 476 544 500 637 578 915 873 821 790 720 690
1931 34 162 218 56 132 310 256 474 408 380 694 773 633 596 496 823 541 731 912 879
1932 28 212 144 110 58 400 450 370 254 308 881 724 632 578 913 547 828 774 503 693
1933 26 204 148 118 54 302 262 468 416 376 691 780 868 921 491 833 536 733 579 646
1936 30 148 212 50 96 288 246 382 436 404 694 587 536 786 489 929 624 880 823 733
1937 58 18 122 192 160 306 252 406 352 464 642 583 532 502 885 829 926 723 683 768
1942 52 12 128 198 166 386 332 454 240 352 595 923 484 829 728 684 886 645 786 545
1943 24 150 200 50 118 418 328 432 270 350 735 581 532 837 770 490 685 630 931 887
1962 32 154 210 64 110 370 328 272 438 398 550 491 912 836 865 770 725 631 676 597
1963 30 194 166 104 60 306 254 400 348 464 543 489 773 870 742 679 587 924 638 836
1964 32 160 214 54 110 300 258 370 448 392 643 832 790 489 865 923 584 534 674 723
1965 26 164 216 58 138 296 242 436 430 342 783 634 827 529 724 684 499 594 914 881
1968 32 146 210 48 112 338 392 252 310 472 543 497 839 782 740 688 633 583 925 864
1969 24 150 206 68 100 396 446 366 260 310 735 588 530 825 868 487 934 642 683 785
1974 28 158 202 54 104 300 248 448 414 350 785 878 838 920 727 687 486 587 540 628
1975 26 162 208 60 104 374 394 282 304 464 734 915 631 594 864 491 824 772 682 549
1994 32 150 196 58 110 298 248 376 446 390 548 492 934 831 866 777 721 631 688 581
1995 34 160 206 48 116 288 248 400 342 478 685 732 929 875 500 532 838 783 643 585
1996 26 162 208 60 104 316 266 378 440 396 548 489 672 818 589 790 737 640 927 887
1997 32 154 206 48 102 308 254 366 432 400 685 827 645 578 500 917 864 547 790 724
2000 34 160 200 62 108 364 326 274 452 384 548 496 642 598 770 912 687 877 823 743
2001 34 162 218 64 128 292 254 404 342 478 543 500 830 786 729 684 629 586 925 880
2006 24 152 198 70 98 394 440 372 242 306 543 492 868 741 934 631 824 779 594 674
2007 24 150 214 64 104 394 460 380 242 312 930 771 631 593 878 826 551 728 681 493
2026 26 166 198 60 100 288 262 386 352 474 694 773 726 829 494 597 544 643 927 875
2027 34 164 206 52 108 350 442 258 412 300 597 771 491 838 881 920 542 642 688 739
2028 32 154 234 60 124 308 262 386 336 462 599 777 502 679 639 924 544 881 830 726
2029 32 148 194 58 114 346 328 248 446 390 546 496 632 586 739 683 913 881 825 780
2032 34 162 194 60 100 310 244 434 416 348 591 779 480 689 628 919 550 866 817 726
2033 24 166 194 68 114 386 332 436 250 354 741 582 539 685 627 480 920 868 821 782
2038 34 160 210 60 104 384 438 382 256 296 791 579 528 880 824 919 481 674 629 741
2039 30 202 158 108 52 302 244 390 356 456 691 778 882 928 495 818 551 737 585 636
"""

def layer_check(games,m,q,g):
    def combine(u,s,sign):
        if m==45:return (u+sign*s)%15+15*((u//15+sign*(s//15))%3)
        return (u+sign*s)%m
    h=2*m
    v=h*q+1
    sq={i*i%q for i in range(1,q)}
    def bit(x):
        require(x%q!=0,'same field position')
        return int(x%q not in sq)
    def point(p):
        require(type(p) is int and 0<=p<2*h*q and p%q,'entry')
        return p//(h*q),p//(m*q)%2,p//q%m,p%q
    def half(p):
        t,l,u,x=point(p)
        return ((2*t+(l^bit(-1)))*m+u)*q+q-x
    def canon(G):
        return sorted(tuple(sorted(pair)) for pair in G)
    slots=Counter()
    weights=Counter()
    special=Counter()
    starters=[[],[]]
    require(len(games)==h//5+1,'number of games')
    require({pow(g,j,q) for j in range(q-1)}==set(range(1,q)),'generator')
    for b,game in enumerate(games):
        require(len(game)==5 and all(len(P)==2 for P in game),'format')
        if b<2:
            require(canon(game)==canon([[half(p) for p in P] for P in game]),'half orbit')
        pts=list(chain.from_iterable(game))
        w=1 if b<2 else 2
        for i,p in enumerate(pts):
            t,l,u,x=point(p)
            require(t==int(b>=1+h//10),'starter index')
            slots[t,l^bit(x),u]+=w
            for j,r in enumerate(pts):
                if i==j:continue
                _,L,U,X=point(r)
                c=bit(x-X)
                partner=i//2==j//2
                weights[partner,l^c,L^c,combine(u,U,-1)]+=w
                if b<2 and r==half(p):
                    special[partner,l^c]+=1
        for j in range((q-1)//2 if b<2 else q-1):
            def dev(p):
                _,l,u,x=point(p)
                return l^(j%2),u,x*pow(g,j,q)%q
            starters[t].append([[dev(p) for p in P] for P in game])
    require(slots==dict.fromkeys(product(range(2),range(2),range(m)),2),'point orbits')
    require(weights=={(p,l,L,u):2 if p else 16 for p,l,L,u in product(range(2),range(2),range(2),range(m))},'pair weights')
    require(special=={(p,l):2 if p else 8 for p,l in product(range(2),range(2))},'factor two')
    counts=Counter()
    for S in starters:
        require(sorted(chain.from_iterable(chain.from_iterable(S)))==list(product(range(2),range(m),range(1,q))),'partial round')
        for G in S:
            pts=list(chain.from_iterable(G))
            for i,j in permutations(range(10),2):
                l,u,x=pts[i]
                L,U,X=pts[j]
                counts[i//2==j//2,l,L,combine(u,U,-1),(x-X)%q]+=1
    require(counts=={(p,l,L,u,x):1 if p else 8 for p,l,L,u,x in product(range(2),range(2),range(2),range(m),range(1,q))},'starter counts')
    print('frame OK',h,q,len(counts)//2,'directed types, including tests on weights and opposite pairs')

    return [[tuple(x*h+l*m+combine(u,s,1) for P in G for l,u,x in P) for G in S]
            for S in starters for s in range(m)]

def double_check(small=False):
    # Projecting away the extra bit gives the 50-label example.
    G851=[[[p%850+850*(p//1700) for p in pair] for pair in game] for game in G1701[:11]]
    if small: return layer_check(G851,25,17,3)
    def split(p):
        require(type(p) is int and 0<=p<6800 and p%17,'code')
        return p//1700,p//850%2,p//425%2,p//17%25,p%17
    def bit(x):
        require(x%17,'zero')
        return int(pow(x,8,17)!=1)
    def canon(G):
        return sorted(tuple(sorted(P)) for P in G)
    W=Counter()
    special=Counter()
    slots=Counter()
    starters=[[] for _ in range(4)]
    for k,G in enumerate(G1701):
        half=k%11<2
        require(len(G)==5 and all(len(P)==2 for P in G),'teams')
        pts=list(chain.from_iterable(G))
        w=1 if half else 2
        if half:
            def opp(p,s):
                return (p//850^s)*850+(p%850//17)*17+17-p%17
            flips=[s for s in (0,1) if canon(G)==canon([[opp(p,s) for p in pair] for pair in G])]
            require(len(flips)==1,'opposite sign')
        for i,p in enumerate(pts):
            t,b,l,u,x=split(p)
            require(t==2*(k//11)+int(k%11>=6),'starter')
            slots[t,l^bit(x),u]+=w
            for j,z in enumerate(pts):
                if i==j:continue
                _,c,L,U,y=split(z)
                d=bit(x-y)
                team=i//2==j//2
                W[team,l^d,L^d,(u-U)%25,b^c]+=w
                if half and z==opp(p,flips[0]):
                    special[team,l^d,b^c]+=1
        for j,b0 in product(range(8 if half else 16),range(2)):
            def dev(p):
                t,b,l,u,x=split(p)
                return b^b0,l^(j%2),u,x*pow(3,j,17)%17
            starters[t].append([[dev(p) for p in P] for P in G])
    require(slots==dict.fromkeys(product(range(4),range(2),range(25)),2),'weighted slots')
    require(W=={(p,l,L,d,b):2 if p else 16 for p,l,L,d,b in product(range(2),range(2),range(2),range(25),range(2))},'pair weights')
    require(special=={(p,l,b):2 if p else 8 for p,l,b in product(range(2),repeat=3)},'special')
    counts=Counter()
    for S in starters:
        require(sorted(chain.from_iterable(chain.from_iterable(S)))==list(product(range(2),range(2),range(25),range(1,17))),'partition')
        for G in S:
            pts=list(chain.from_iterable(G))
            for i,j in permutations(range(10),2):
                b,l,u,x=pts[i]
                c,L,U,y=pts[j]
                counts[i//2==j//2,b,c,l,L,(u-U)%25,(x-y)%17]+=1
    require(counts=={(p,b,c,l,L,u,x):1 if p else 8 for p,b,c,l,L,u,x in product(range(2),range(2),range(2),range(2),range(2),range(25),range(1,17))},'starter counts')
    print('frame OK 100 17',len(counts)//2,'directed types')

    return [[tuple(x*100+(2*b+l)*25+(u+s)%25 for P in G for b,l,u,x in P)
             for G in S] for S in starters for s in range(25)]

def admissible(m):
    def e(i):return m>>i&1
    return all(e(4*d-1)==e(2*d-1)^e(2*d) for d in (1,2))

def table629():
    out={}
    for line in POWERS629.splitlines():
        if not line:continue
        m,*values=map(int,line.split())
        require(m not in out and len(values)==20 and all(0<=a<960 for a in values),'table row')
        out[m]=values
    require(set(out)=={m for m in range(2048) if admissible(m)} and len(out)==512,'table keys')
    return out

def decode629(values):
    U=[0,1,1,4,4,0,2,2,3,3,0,1,2,3,4,0,1,2,3,4]
    def point(i,f):
        v=values[i]
        return v//12%2,U[i],v%12^f
    games=[]
    for start,end in ((0,5),(5,10),(10,20)):
        G=[]
        for i in range(start,end):
            j,f=divmod(values[i]//24,2)
            require(start<=j<end and values[j]//24==2*i+f,'partners')
            require((i!=j or f==1) and (start!=10 or f==0),'partner sign')
            if j<i:continue
            G.append([point(i,0),point(j,f)])
            if i!=j and start!=10:G.append([point(i,1),point(j,1^f)])
        require(len(G)==5,'pairs')
        games.append(G)
    return games

def check_powers(table):
    for m,row in table.items():
        pts=Counter()
        pairs=Counter()
        for i,G in enumerate(decode629(row)):
            t=int(i==2)
            w=1+t
            L=list(chain.from_iterable(G))
            require(len({x for _,_,x in L})==10,'different field entries')
            if not t:
                def canon(g):return sorted(tuple(sorted(P)) for P in g)
                require(canon(G)==canon([[(l,u,x^1) for l,u,x in P] for P in G]),'half symmetry')
            for j,(l,u,x) in enumerate(L):
                a,s=divmod(x,2)
                pts[t,l^(a%2),u]+=w
                for k,(r,v,y) in enumerate(L):
                    if k==j:continue
                    b,z=divmod(y,2)
                    d=abs(a-b)
                    pos=0 if d==0 else 2*d-1+(s^z)
                    sign=(min(a,b)%2)^((m>>pos)&1)
                    pairs[j//2==k//2,l^sign,r^sign,(u-v)%5]+=w
        require(pts==dict.fromkeys(product(range(2),range(2),range(5)),2),'orbit points')
        require(pairs=={(p,l,r,u):2 if p else 16 for p,l,r,u in product(range(2),range(2),range(2),range(5))},'orbit differences')
    print('uniform frame proof OK',len(table),'sign words')

def powers_prime(table,q,g):
    require({pow(g,j,q) for j in range(q-1)}==set(range(1,q)) and q>=13 and q%4==1,'prime and generator')
    signs=[2]+[1+s*pow(g,d,q) for d in range(1,6) for s in (-1,1)]
    m=sum(int(pow(y,(q-1)//2,q)!=1)<<i for i,y in enumerate(signs))
    games=decode629(table[m])
    def dev(t,p,j):
        l,u,x=p
        a,s=divmod(x,2)
        return (((l^(j%2))*5+u),(-1)**s*pow(g,a+j,q)%q)
    starters=[[],[]]
    for i,G in enumerate(games):
        t=int(i==2)
        for j in range(q-1 if t else (q-1)//2):
            starters[t].append([[dev(t,z,j) for z in P] for P in G])
    counts=Counter()
    for S in starters:
        require(sorted(chain.from_iterable(chain.from_iterable(S)))==list(product(range(10),range(1,q))),'prime partition')
        for G in S:
            L=list(chain.from_iterable(G))
            for i,j in permutations(range(10),2):
                a,x=L[i]
                b,y=L[j]
                counts[i//2==j//2,a//5,b//5,(a-b)%5,(x-y)%q]+=1
    require(counts=={(p,l,r,d,z):1 if p else 8 for p,l,r,d,z in product(range(2),range(2),range(2),range(5),range(1,q))},'prime differences')
    return starters


def full10(starters,q):
    rows = [[tuple(10*x+a//5*5+(a+s)%5 for P in G for a,x in P) for G in S]
            for S in starters for s in range(5)]
    return filled(10,q,rows)


if __name__ == "__main__":
    main()
