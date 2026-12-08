#!/usr/bin/env python3
"""T4: curvas RD de uma sequência em várias configurações do FCGS, com o V-PCC de referência (env analysis).

Pedido do central de 08/12, 16:00: manwithfruit_tracked com o FCGS oficial (div 2, ms 0, sem T17/T18),
antes da T18 (div 4 + T17) e depois (div 4 + T17 + T18), mais o V-PCC. Eixo x: taxa em bytes (log);
eixo y: RGB-PSNR. Rótulos diretos nas curvas, sem número em cada ponto.

Fontes (nenhum número digitado):
  --bytes    CSV da T8 (analysis/t8/manwithfruit_bytes_3curvas.csv): curva, lambda, chunk_div, mem_sched,
             sync_shapes, R_total_bytes, rgb_psnr (4 casas)
  --results  results.csv do collect (V-PCC da mesma sequência, série vpcc)
Curva monotônica: interpolante PCHIP do template (log da taxa em função do PSNR, o domínio do BD-rate).
Curva não monotônica: segmentos retos na ordem da taxa, tracejados, e "(não monotônica)" no rótulo.

Uso: t4_fig_configs.py --bytes analysis/t8/manwithfruit_bytes_3curvas.csv \\
       --results analysis/t4_0712/results.csv --scene manwithfruit_tracked \\
       --out analysis/t4_0712/figuras_resultados/rd_manwithfruit_tracked_configuracoes
"""
import argparse, csv, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze  # noqa: E402
import bdrate   # noqa: E402

# paleta categórica (skill dataviz, palette.md), na ordem fixa; V-PCC e FCGS final como nas outras figuras
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
MARKERS = ["o", "o", "s", "D"]


def fcgs_label(r):
    cd, ms, sy = int(r["chunk_div"]), int(r["mem_sched"] or 0), int(r["sync_shapes"] or 0)
    if ms == 0 and sy == 0:
        return f"FCGS oficial (div {cd})"
    parts = [f"div {cd}"] + ([f"ms {ms} (T17)"] if ms else []) + ([f"sync {sy} (T18)"] if sy else [])
    return "FCGS " + ", ".join(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--bytes", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--scene", default="manwithfruit_tracked")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()

    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    curves = []   # (rótulo, [(taxa, psnr)])
    ref = [r for r in analyze.load_rows(a.results) if r["series"] == "vpcc" and r["scene"] == a.scene]
    if not ref:
        sys.exit(f"sem pontos do V-PCC de {a.scene} em {a.results}")
    curves.append(("V-PCC (TMC2 release-28.0, 1F-C2)", [(r["rate_bytes"], r["psnr_rgb_avg"]) for r in ref]))
    groups = {}
    with open(a.bytes, newline="") as f:
        for r in csv.DictReader(f):
            groups.setdefault(r["curva"], []).append(r)
    order = sorted(groups, key=lambda k: (int(groups[k][0]["sync_shapes"] or 0), int(groups[k][0]["mem_sched"] or 0)),
                   reverse=True)   # final (T17 + T18) primeiro: recebe a cor do FCGS das outras figuras
    for k in order:
        rs = groups[k]
        curves.append((fcgs_label(rs[0]), [(float(r["R_total_bytes"]), float(r["rgb_psnr"])) for r in rs]))

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ends = []
    for i, (lbl, pts) in enumerate(curves):
        pts = sorted(pts)
        r = np.array([p[0] for p in pts]); d = np.array([p[1] for p in pts])
        mono = bool(np.all(np.diff(d) > 0) and np.all(np.diff(r) > 0))
        col = COLORS[i]
        if mono:
            g = np.linspace(d.min(), d.max(), 400)
            lr = np.array(bdrate.template_curve(list(r), list(d), list(g)))
            ax.plot(10 ** lr, g, color=col, lw=2, zorder=2)
        else:   # as não monotônicas podem coincidir: a desenhada antes fica mais larga, por baixo
            ax.plot(r, d, color=col, lw=3.2 if i == len(curves) - 1 else 1.6, ls="--", zorder=2 if i == len(curves) - 1 else 2.5)
            lbl += " (não monotônica)"
        ax.plot(r, d, MARKERS[i], ms=6.5, color=col, mec="white", mew=1.4, zorder=3 if i < len(curves) - 1 else 2.8)
        ends.append([r[-1], d[-1], lbl, col])
    # rótulos diretos no último ponto (maior taxa), afastados verticalmente se colidirem
    ymin = min(p[1] for _, pts in curves for p in pts); ymax = max(p[1] for _, pts in curves for p in pts)
    gap = 0.045 * (ymax - ymin)
    ends.sort(key=lambda e: e[1])
    ys = [e[1] for e in ends]
    for j in range(1, len(ys)):
        ys[j] = max(ys[j], ys[j - 1] + gap)
    xl = max(e[0] for e in ends) * 1.08   # todos os rótulos na mesma coluna, à direita das curvas
    for (x, y, lbl, col), yl in zip(ends, ys):
        ax.annotate(lbl, (x, y), xytext=(xl, yl), fontsize=8.5, color=analyze.INK, va="center",
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.9, shrinkA=0, shrinkB=4))
    ax.set_xscale("log")
    xs = [p[0] for _, pts in curves for p in pts]
    ax.set_xlim(min(xs) / 1.08, max(xs) * 2.3)   # espaço à direita para os rótulos
    ax.set_ylim(ymin - 0.04 * (ymax - ymin), ymax + 0.06 * (ymax - ymin))
    fmt = FuncFormatter(lambda v, _: f"{v / 1e6:g}")
    ax.xaxis.set_major_formatter(fmt); ax.xaxis.set_minor_formatter(fmt)
    ax.set_xlabel("taxa (10⁶ bytes, escala log)", fontsize=9.5, color=analyze.INK2)
    ax.set_ylabel("RGB-PSNR (dB)", fontsize=9.5, color=analyze.INK2)
    ax.set_title(f"{a.scene}: FCGS em três configurações e V-PCC", fontsize=10.5, color=analyze.INK, loc="left")
    ax.grid(True, which="major", color=analyze.GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bdbdbd")
    ax.tick_params(which="both", colors=analyze.INK2, labelsize=8.5)
    fig.text(0.01, 0.01, f"FCGS: {a.bytes} (RGB-PSNR com 4 casas). V-PCC: {a.results}.\n"
             "T17 = cálculo em lotes (--mem_sched); T18 = --sync_shapes. Tracejado: curva não monotônica, "
             "segmentos retos na ordem da taxa.", fontsize=7, color=analyze.INK2, va="bottom")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out.with_suffix(".png"), dpi=200)
    fig.savefig(a.out.with_suffix(".pdf"))
    print(f"-> {a.out}.png e .pdf", file=sys.stderr)


if __name__ == "__main__":
    main()
