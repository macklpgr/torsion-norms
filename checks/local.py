"""Exact tests of the examples, coefficient bounds and direct-summand construction."""
from fractions import Fraction as Q
from itertools import product
from math import gcd


def quadratic_maps():
    # Enumerate q:C2 x C4 -> C8 without assuming the coefficient formula.
    # q(-x)=q(x) and q(2x)=4q(x) determine the other four entries.
    group = list(product(range(2), range(4)))
    add = lambda x, y: ((x[0]+y[0]) % 2, (x[1]+y[1]) % 4)
    found = set()
    for a, b, c, d in product(range(8), repeat=4):
        values = (0, b, 4*b % 8, b, a, c, d, c)
        q = dict(zip(group, values))
        if any(q[add(x, x)] != 4*q[x] % 8 for x in group):
            continue
        p = {(x, y): (q[add(x, y)]-q[x]-q[y]) % 8 for x in group for y in group}
        if all(p[add(x, y), z] == (p[x, z]+p[y, z]) % 8
               for x, y, z in product(group, repeat=3)):
            found.add(values)
    predicted = {tuple((a*x*x+b*y*y+c*x*y) % 8 for x, y in group)
                 for a, b, c in product(range(0, 8, 2), range(8), (0, 4))}
    assert found == predicted and len(found) == 64


def direct_summand():
    # B = C2 x C6, E = C6 x C6, target C12.  Equation (2) gives
    # 4 choices for the first square, 12 for the second and 2 mixed.
    group = list(product(range(2), range(6)))
    coefficients = list(product(range(0, 12, 3), range(12), (0, 6)))

    def evaluate(coeff, point):
        a, b, c = coeff
        x, y = point
        return (a*x*x + b*y*y + c*x*y) % 12

    def combined(blocks):
        # Pull back along reduction of the first coordinate in each block.
        return sum(evaluate(coeff, (x % 2, y))
                   for coeff, (x, y) in zip(coefficients, blocks)) % 12

    tables = set()
    for j, coeff in enumerate(coefficients):
        values = []
        blocks = [(0, 0)] * len(coefficients)
        for x, y in group:
            blocks[j] = (3*x, y)
            values.append(combined(blocks))
            assert values[-1] == evaluate(coeff, (x, y))
        tables.add(tuple(values))
    assert len(tables) == 96

    # Restriction from C4 to its subgroup of order two, with target C8.
    # All eight possible values at 1 restrict to values killed by two.
    assert {4*a % 8 for a in range(8)} == {0, 4}
    assert 4*2 % 8 == 0 and 2*2 % 8 != 0  # value 2 has order four


# Polynomials over Q, constant term first.
def trim(p):
    while p and not p[-1]:
        p.pop()
    return p


def add(p, q):
    r = [Q(0)] * max(len(p), len(q))
    for a in (p, q):
        for i, x in enumerate(a):
            r[i] += x
    return trim(r)


def mul(p, q):
    r = [Q(0)] * (len(p)+len(q)-1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i+j] += x*y
    return trim(r)


def derivative(p):
    return [i*Q(p[i]) for i in range(1, len(p))]


def remainder(p, q):
    r = list(map(Q, p))
    while len(r) >= len(q):
        c = r[-1]/q[-1]
        for j, y in enumerate(q):
            r[len(r)-len(q)+j] -= c*y
        trim(r)
    return r


def resultant(p, q):
    """Euclidean recursion, including leading coefficients and the swap sign."""
    n, m = len(p)-1, len(q)-1
    if min(n, m) < 0:
        return Q(0)
    if m == 0:
        return Q(q[0])**n
    r = remainder(p, q)
    return (-1)**(n*m) * Q(q[-1])**(n-len(r)+1) * resultant(q, r)


def genus_two():
    x, y = [0, 1], [-2, 1]
    h = [-Q(1, 2), Q(1, 2), -2, 1]
    f = mul(mul(x, y), h)
    assert -resultant(h, derivative(h)) == -Q(53, 4)
    assert resultant(f, derivative(f))
    assert resultant(x, mul(y, h)) == resultant(y, mul(x, h)) == 1
    assert resultant(x, y) == -2
    assert resultant(mul(x, y), h) == -Q(1, 4)


def interpolation():
    # F_1 = x and F_2 = (x-1)G, with G irreducible over Q and G(1)=1.
    # Vary the last factor H, keeping H = 1 mod G.  The mixed
    # resultant is -2.  Test the two diagonal resultants independently.
    x, y, g = [0, 1], [-1, 1], [2, -2, 1]
    f2 = mul(y, g)
    f0 = mul(x, f2)
    assert resultant(x, f2) == -2
    for u, v in product((Q(-3), Q(1), Q(5, 7)), (Q(2), Q(-1, 3))):
        a = (-u/2-1)/2
        b = v/2-1-a
        for c in range(12):
            h = add(add([1], mul(g, [a, b])), mul(f0, [c, 1]))
            f = mul(f0, h)
            if resultant(f, derivative(f)):
                break
        else:
            raise AssertionError("No squarefree representative")
        assert len(f) == 10 and f[-1] == 1  # degree 9, admissible for m = 4
        assert remainder(h, g) == [1]
        assert resultant(x, mul(f2, h)) == u
        assert resultant(f2, mul(x, h)) == v
        # Resultant of the union, with both orientations of the mixed factor.
        assert resultant(f0, h) == -u*v/4
        # The discriminant of F_2 accounts for the pairs inside its root set.
        assert resultant(f2, derivative(f)) == resultant(f2, derivative(f2))*v


def quadratic_field():
    # At a = sqrt(2) and b = 2 sqrt(2), prescribe derivatives
    # 1 + sqrt(2) and 1 - sqrt(2) using one rational polynomial H.
    ma, mb = [-2, 0, 1], [-8, 0, 1]
    f0 = mul(ma, mb)
    h = add(mul(mb, [Q(2, 144), Q(1, 144)]),
            mul(ma, [Q(-4, 576), Q(1, 576)]))
    f = mul(f0, add(h, mul(f0, [0, 1])))
    assert len(f) == 10 and f[-1] == 1 and resultant(f, derivative(f))
    assert remainder(derivative(f), ma) == [1, 1]
    assert remainder(derivative(f), mb) == [1, -Q(1, 2)]


def periods():
    for m in range(2, 257):
        b = m*gcd(m, 2)
        e = 2 if m % 2 else 1-m
        assert Q(e*(1-m), 2*m) % 1 == Q(1, b)
        assert gcd(m*m, 2*m) == b


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so all checks are active")
    quadratic_maps()
    direct_summand()
    genus_two()
    interpolation()
    quadratic_field()
    periods()
    print("PASS. 64 quadratic maps, 96 direct-summand restrictions, "
          "genus-two example, 6 rational interpolations, quadratic field, m = 2..256.")
