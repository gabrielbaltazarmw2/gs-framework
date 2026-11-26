"""T4: BD-rate do template WG7N1646 (porte fiel do VBA) e conferência com o scipy.

Origem do porte: módulo VBA `bdratemodule` de ctc/templates/WG7N1646_template.xlsm do
mpeg-pcc-tmc2, tag release-28.0 (f891c01). O Summary chama
    bdRateExtend(rateA, distA, rateB, distB)          (bMode = "None", bRange = False)
com A = anchor (referência) e B = proposta (testado), sobre 6 linhas por sequência.
Funções portadas: pchipend, bubbleSortTwo, addValues, removeDuplicates, intCurve,
bdRIntEnh, bdRateExtend. Índices começam em 1, como no VBA, e os vetores têm zeros nas
posições não usadas (o VBA lê H(0) = 0 quando a curva tem só 2 pontos).

Retorno: BD-rate como fração (−0,10 = testado gasta 10% menos taxa na mesma qualidade).
O template devolve o texto "No overlap" sem faixa comum; aqui isso vira NoOverlap.
Divisão por zero (dois pontos com a mesma taxa) é erro no Excel e o IFERROR do Summary
deixa a célula vazia; aqui vira ZeroDivisionError, que o chamador tem de reportar.
"""
import math


class NoOverlap(Exception):
    pass


def _pchipend(h1, h2, del1, del2):
    d = ((2 * h1 + h2) * del1 - h1 * del2) / (h1 + h2)
    if d * del1 < 0:
        d = 0.0
    elif (del1 * del2 < 0) and (abs(d) > abs(3 * del1)):
        d = 3 * del1
    return d


def _bubble_sort_two(a, b, n):
    """Ordena a[1..n] crescente levando b junto (troca só se a[i-1] > a[i])."""
    while True:
        newn = 0
        for i in range(2, n + 1):
            if a[i - 1] > a[i]:
                a[i - 1], a[i] = a[i], a[i - 1]
                b[i - 1], b[i] = b[i], b[i - 1]
                newn = i
        n = newn
        if n == 0:
            break


def _add_values(rate, dist, log_rate, log_dist):
    """addValues: percorre de trás para frente e pula células vazias (None)."""
    i = 1
    for j in range(len(rate), 0, -1):
        r, d = rate[j - 1], dist[j - 1]
        if r is not None and d is not None:
            log_rate[i] = math.log10(r)
            log_dist[i] = d
            i += 1
    return i - 1


def _remove_duplicates(log_rate, log_dist, elements):
    d_el = 1
    c_el = elements - 1
    i = 1
    while i < c_el + 1:
        if log_rate[i] == log_rate[i + 1] and log_dist[i] == log_dist[i + 1]:
            j = i + 1
            while j < c_el + 1:
                log_rate[j] = log_rate[j + 1]
                log_dist[j] = log_dist[j + 1]
                j += 1
            c_el -= 1
            d_el += 1
        else:
            d_el += 1
        i += 1
    return d_el


def _int_curve(x, y, low, high, n):
    H = [0.0] * (n + 3)
    delta = [0.0] * (n + 3)
    for i in range(1, n):
        if x[i + 1] == x[i]:
            x[i + 1] = x[i] * 1.0000000001
        H[i] = x[i + 1] - x[i]
        delta[i] = (y[i + 1] - y[i]) / H[i]
    D = [0.0] * (n + 3)
    D[1] = _pchipend(H[1], H[2], delta[1], delta[2])
    for i in range(2, n):
        D[i] = (3 * H[i - 1] + 3 * H[i]) / ((2 * H[i] + H[i - 1]) / delta[i - 1]
                                            + (H[i] + 2 * H[i - 1]) / delta[i])
    D[n] = _pchipend(H[n - 1], H[n - 2], delta[n - 1], delta[n - 2])
    C = [0.0] * (n + 3)
    B = [0.0] * (n + 3)
    for i in range(1, n):
        C[i] = (3 * delta[i] - 2 * D[i] - D[i + 1]) / H[i]
        B[i] = (D[i] - 2 * delta[i] + D[i + 1]) / (H[i] * H[i])
    result = 0.0
    for i in range(1, n):
        s0 = min(max(x[i], low), high) - x[i]
        s1 = min(max(x[i + 1], low), high) - x[i]
        if s1 > s0:
            result += (s1 - s0) * y[i]
            result += (s1 * s1 - s0 * s0) * D[i] / 2
            result += (s1 * s1 * s1 - s0 * s0 * s0) * C[i] / 3
            result += (s1 * s1 * s1 * s1 - s0 * s0 * s0 * s0) * B[i] / 4
    return result, (x, y, D, C, B, n)


def _prepare(rate, dist):
    """Pontos como o bdRIntEnh os deixa: ordenados por PSNR, sem pares repetidos."""
    n = len(rate)
    lr = [0.0] * (n + 3)
    ld = [0.0] * (n + 3)
    n = _add_values(rate, dist, lr, ld)
    _bubble_sort_two(ld, lr, n)
    n = _remove_duplicates(lr, ld, n)
    return lr, ld, n


def _bdr_int_enh(rate, dist, low, high):
    lr, ld, n = _prepare(rate, dist)
    if ld[1] > low:                       # extrapolação (não ocorre no modo "None")
        for i in range(1, n + 1):
            lr[n + 2 - i] = lr[n + 1 - i]
            ld[n + 2 - i] = ld[n + 1 - i]
        n += 1
        ld[1] = low
        lr[1] = lr[2] + (low - ld[2]) * (lr[2] - lr[3]) / (ld[2] - ld[3])
    if ld[n] < high:
        ld[n + 1] = high
        lr[n + 1] = lr[n] + (high - ld[n]) * (lr[n] - lr[n - 1]) / (ld[n] - ld[n - 1])
        n += 1
    return _int_curve(ld, lr, low, high, n)


def common_range(dist_a, dist_b):
    da = [d for d in dist_a if d is not None]
    db = [d for d in dist_b if d is not None]
    if min(da) > max(db) or min(db) > max(da):
        raise NoOverlap()
    return max(min(da), min(db)), min(max(da), max(db))


def bd_rate_template(rate_a, dist_a, rate_b, dist_b):
    """bdRateExtend no modo do Summary. A = referência (anchor), B = testado."""
    lo, hi = common_range(dist_a, dist_b)
    va, _ = _bdr_int_enh(rate_a, dist_a, lo, hi)
    vb, _ = _bdr_int_enh(rate_b, dist_b, lo, hi)
    avg = (vb - va) / (hi - lo)
    return 10.0 ** avg - 1.0


def template_curve(rate, dist, psnr_grid):
    """log10(taxa) do interpolante do template avaliado em psnr_grid (para a figura)."""
    lr, ld, n = _prepare(rate, dist)
    _, (x, y, D, C, B, n) = _int_curve(ld, lr, ld[1], ld[n], n)
    out = []
    for p in psnr_grid:
        if p < x[1] or p > x[n]:
            out.append(float("nan"))
            continue
        i = max(k for k in range(1, n) if x[k] <= p) if p < x[n] else n - 1
        s = p - x[i]
        out.append(y[i] + s * (D[i] + s * (C[i] + s * B[i])))
    return out


def bd_rate_scipy(rate_a, dist_a, rate_b, dist_b):
    """Conferência independente: PchipInterpolator(PSNR -> log10 taxa).integrate."""
    import numpy as np
    from scipy.interpolate import PchipInterpolator

    def integral(rate, dist, lo, hi):
        pts = sorted((d, math.log10(r)) for r, d in zip(rate, dist)
                     if r is not None and d is not None)
        x = np.array([p[0] for p in pts]); y = np.array([p[1] for p in pts])
        return PchipInterpolator(x, y).integrate(lo, hi)

    lo, hi = common_range(dist_a, dist_b)
    avg = (integral(rate_b, dist_b, lo, hi) - integral(rate_a, dist_a, lo, hi)) / (hi - lo)
    return float(10.0 ** avg - 1.0)
