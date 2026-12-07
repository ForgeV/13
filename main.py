
import gc
import math
import random
import time

random.seed(42)

def print_table(headers, rows, title=None):
    rows = [[str(c) for c in r] for r in rows]
    widths = [len(h) for h in headers]
    for r in rows:
        for i, c in enumerate(r):
            widths[i] = max(widths[i], len(c))
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    fmt = "|" + "|".join(" {:^%d} " % w for w in widths) + "|"
    if title:
        print(title)
    print(sep)
    print(fmt.format(*headers))
    print(sep)
    for r in rows:
        print(fmt.format(*r))
    print(sep)


def header(text):
    print("\n" + "=" * 78)
    print(text)
    print("=" * 78)


def fast_pow(a, x, p, trace=None):
    result = 1 % p
    base = a % p
    mults = 0
    step = 0
    while x > 0:
        step += 1
        x_before = x
        bit = x & 1
        base_used = base
        action = "-"
        if bit:
            result = result * base % p
            mults += 1
            action = "res=res*base"
        x >>= 1
        if x > 0:
            base = base * base % p
            mults += 1
        if trace is not None:
            trace.append([step, x_before, bin(x_before)[2:], bit, base_used,
                          action, result, base if x > 0 else "-", mults])
    return result, mults


def brute_force_log(a, y, p):
    cur = 1
    a %= p
    y %= p
    for x in range(1, p):
        cur = cur * a % p
        if cur == y:
            return x
    return None


def bsgs(a, y, p, trace=False):
    a %= p
    y %= p
    m = math.isqrt(p) + 1
    baby = {}
    cur = y
    for j in range(m):
        baby[cur] = j
        cur = cur * a % p
    if trace:
        print(f"p = {p}, a = {a}, y = {y};  m = isqrt(p) + 1 = {m}")
        rows = []
        v = y
        for j in range(m):
            rows.append([j, v])
            v = v * a % p
        print_table(["j", "y*a^j mod p"], rows, "Шаги младенца:")
    am, _ = fast_pow(a, m, p)
    if trace:
        print("{a}^{m} mod {p} = {am}")
    giant = 1
    rows = []
    answer = None
    for i in range(1, m + 1):
        giant = giant * am % p
        hit = giant in baby
        if trace:
            rows.append([i, giant, baby[giant] if hit else "-",
                         f"x = {i}*{m} - {baby[giant]} = {i * m - baby[giant]}" if hit else "нет"])
        if hit:
            answer = i * m - baby[giant]
            break
    if trace:
        print_table(["i", "a^(i*m) mod p", "j", "результат"], rows, "Шаги великана:")
    return answer


def is_prime(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for q in small:
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for q in small:
        z, _ = fast_pow(q, d, n)
        if z in (1, n - 1):
            continue
        for _ in range(s - 1):
            z = z * z % n
            if z == n - 1:
                break
        else:
            return False
    return True


def random_prime(bits):
    while True:
        n = random.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(n):
            return n


# ----------------------------------------------------------------------------
# Задание 13.1
# ----------------------------------------------------------------------------
def task_13_1():
    header("ЗАДАНИЕ 13.1. Трассировка алгоритмов и проверка метода Шенкса")

    print("\n--- Трассировка быстрого возведения в степень ---")
    for a, x, p in [(3, 13, 17), (7, 560, 561), (2, 1000, 1009)]:
        tr = []
        res, cnt = fast_pow(a, x, p, tr)
        print_table(["шаг", "x", "x (bin)", "бит", "base", "действие", "res", "base^2", "умнож."], tr)
        print(f"Результат: {a}^{x} mod {p} = {res},  умножений: {cnt}")

    print("\n--- Трассировка метода Шенкса ---")
    for a, y, p in [(3, 13, 17), (5, 8, 23), (2, 57, 101)]:
        x = bsgs(a, y, p, trace=True)
        xb = brute_force_log(a, y, p)
        chk, _ = fast_pow(a, x, p)
        print(f"Шенкс: x = {x};  перебор: x = {xb};  проверка {a}^{x} mod {p} = {chk}")

    print("\n--- Сравнение метода Шенкса и перебора ---")
    a, p = 5, 23
    rows, ok = [], True
    for y in range(1, p):
        xs, xb = bsgs(a, y, p), brute_force_log(a, y, p)
        ok &= (xs == xb)
        rows.append([y, xs, xb, "да" if xs == xb else "НЕТ"])
    print_table(["y", "Шенкс", "перебор", "совпало"], rows,f"Полная таблица для a = {a}, p = {p}:")

    total = good = 0
    for a, p in [(2, 101), (3, 1009), (2, 2003)]:
        for y in range(1, p):
            total += 1
            good += bsgs(a, y, p) == brute_force_log(a, y, p)
    for _ in range(300):
        p = random_prime(random.randint(6, 14))
        a = random.randint(2, p - 2)
        y = random.randint(1, p - 1)
        total += 1
        good += bsgs(a, y, p) == brute_force_log(a, y, p)
    print(f"\nПроверка: совпадений {good} из {total} -> "f"{'методы дают одинаковые результаты' if good == total else 'ЕСТЬ РАСХОЖДЕНИЯ'}")

def task_13_2_1():
    header("ЗАДАНИЕ 13.2.1. Число умножений")
    cases = [(3, 13, 17), (2, 1023, 1009), (5, 1024, 10007), (7, 65535, 65537),
             (11, 123456789, 1000000007), (2, (1 << 40) - 1, (1 << 61) - 1),
             (3, 1 << 50, (1 << 61) - 1)]
    for _ in range(8):
        p = random_prime(random.randint(10, 64))
        cases.append((random.randint(2, p - 1), random.randint(2, p - 1), p))
    rows, allok = [], True
    for a, x, p in cases:
        _, m = fast_pow(a, x, p)
        lo, hi = math.log2(x), 2 * math.log2(x)
        ok = lo <= m <= hi
        allok &= ok
        rows.append([a, x, p, f"{lo:.3f} <= {m} <= {hi:.3f}", "OK" if ok else "НЕТ"])
    print_table(["a", "x", "p", "log2(x) <= M <= 2*log2(x)", "верно"], rows)

def measure(func, inputs, reps, trials):
    gc.disable()
    try:
        total = 0.0
        for args in inputs:
            best = None
            for _ in range(trials):
                t0 = time.perf_counter()
                for _ in range(reps):
                    func(*args)
                t = (time.perf_counter() - t0) / reps
                best = t if best is None or t < best else best
            total += best
        return total / len(inputs)
    finally:
        gc.enable()


def convergence_report(ns, T, scale):
    C = [t / s for t, s in zip(T, scale)]
    rows, K = [], [None]
    for k in range(len(ns)):
        if k > 0:
            cavg = sum(C[:k]) / k
            K.append(C[k] / cavg)
        else:
            cavg = None
        rows.append([ns[k], f"{T[k] * 1e6:.3f}", f"{scale[k]:.3f}", f"{C[k] * 1e9:.1f}",
                     "-" if cavg is None else f"{cavg * 1e9:.1f}",
                     "-" if k == 0 else f"{K[k]:.4f}"])
    return C, K, rows


def task_13_2_2():
    header("ЗАДАНИЕ 13.2.2. Время fast_pow в зависимости от p")
    bit_list = list(range(32, 63, 2))        # рост p: каждый раз +2 бита (p растёт в 4 раза)
    ps, T = [], []
    for bits in bit_list:
        p = random_prime(bits)
        inputs = [(random.randint(2, p - 1), random.randint(2, p - 1), p) for _ in range(10)]
        T.append(measure(fast_pow, inputs, reps=1500, trials=9))
        ps.append(p)
    L = [math.log2(p) for p in ps]
    C, K, rows = convergence_report(bit_list, T, L)
    print_table(["бит p", "T, мкс", "log2(p)", "C = T/log2(p), нс", "Cср (пред.), нс", "K = C/Cср"], rows,"Среднее по 10 случайным (a, x, p) для каждого размера p")
    devs = [abs(k - 1) for k in K[1:]]
    mean_dev, max_dev = sum(devs) / len(devs), max(devs)
    print(f"\nК: среднее = {mean_dev:.4f}, максимум = {max_dev:.4f}; "f"константа C ~ {sum(C) / len(C) * 1e9:.1f} нс на бит.")

def task_13_3():
    header("ЗАДАНИЕ 13.3. Время метода Шенкса")
    bit_list = list(range(12, 27, 2))
    ps, T = [], []
    for bits in bit_list:
        p = random_prime(bits)
        inputs = []
        for _ in range(10):
            a = random.randint(2, p - 2)
            x = random.randint(1, p - 2)
            y, _ = fast_pow(a, x, p)
            inputs.append((a, y, p))
        m = math.isqrt(p) + 1
        reps = max(1, min(50, 20000 // m))
        T.append(measure(bsgs, inputs, reps=reps, trials=9))
        ps.append(p)
        for a, y, pp in inputs:
            xf = bsgs(a, y, pp)
            r, _ = fast_pow(a, xf, pp)
            assert r == y
    S = [math.sqrt(p) for p in ps]
    C, K, rows = convergence_report(bit_list, T, S)
    rows = [[bit_list[k], ps[k]] + rows[k][1:] for k in range(len(ps))]
    print_table(["бит p", "p", "T, мкс", "sqrt(p)", "C = T/sqrt(p), нс", "Cср (пред.), нс", "K = C/Cср"], rows,"Среднее по 10 случайным (a, y, p) для каждого p")
    devs = [abs(k - 1) for k in K[1:]]
    mean_dev, max_dev = sum(devs) / len(devs), max(devs)
    print(f"\nК: среднее = {mean_dev:.4f}, максимум = {max_dev:.4f}; "f"константа C ~ {sum(C) / len(C) * 1e9:.1f} нс на sqrt(p).")

task_13_1()
task_13_2_1()
task_13_2_2()
task_13_3()