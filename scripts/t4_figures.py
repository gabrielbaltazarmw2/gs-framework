#!/usr/bin/env python3
"""T4: figuras e tabela de médias por classe para a seção de resultados (env analysis).

Não calcula nada novo: lê o results.csv do collect.py, usa o mesmo porte do bdRateExtend
(scripts/bdrate.py) e a mesma comparação de configs/analysis.json que o analyze.py.
Os formatos podem mudar com o esqueleto da seção de resultados (T20): ajuste aqui, nunca à mão.

Saídas em <out>/:
  figuras_resultados/rd_<cena>.png e .pdf   uma por sequência: RGB-PSNR × taxa (bytes, log),
      testado e referência, faixa comum de qualidade sombreada, pontos fora dela com marcador
      vazio, eixo de PSNR cobrindo as duas curvas inteiras, legenda com a configuração lida
      dos próprios pontos (codec_params, method_version, tools_version)
  medias_por_classe.csv e .md   média aritmética dos BD-rates por classe (forward-facing e
      object-centric, classe de configs/scenes.json), como o Summary do WG7N1646, por métrica

Uso: t4_figures.py analysis/t4_0712/results.csv --out analysis/t4_0712 [--comparison principal_1F-C2]
"""
import argparse, csv, json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze  # noqa: E402
import bdrate   # noqa: E402

FW = Path(__file__).resolve().parent.parent
METRIC = "psnr_rgb_avg"
CLASSES = {"forward_facing": "forward-facing", "object_centric": "object-centric"}


def config_label(cfg, series, pts):
    """Rótulo da legenda com a configuração lida dos pontos (não digitada)."""
    base = cfg["series"].get(series, {}).get("label", series)
    keys = cfg.get("coherence_keys", {}).get(series, [])   # só as chaves que valem para a série inteira
    cps = {json.dumps({k: json.loads(p.get("codec_params") or "{}").get(k) for k in keys}, sort_keys=True)
           for p in pts}
    cp = json.loads(next(iter(cps))) if len(cps) == 1 else {}
    if series == "fcgs":
        extra = f"div {cp.get('chunk_div')}, ms {cp.get('mem_sched')}, sync {cp.get('sync_shapes')}"
    elif series == "vpcc":
        extra = f"{str(cp.get('condition', '')).split(' ')[0]}, commit {str(pts[0]['method_version'])[:7]}"
    else:
        extra = ""
    if len(cps) > 1:
        extra += " (configuração NÃO única)"
    return f"{base} · {extra}" if extra else base


def metric_version(pts):
    v = {str(p["tools_version"]).split(" ")[0] for p in pts}
    return next(iter(v)) if len(v) == 1 else "VERSÕES MISTURADAS"


def rd_figure(path, scene, frame, ref_lbl, test_lbl, ref, test, mver):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    ru = [p for p in ref if p["rate_bytes"] is not None and p[METRIC] is not None]
    tu = [p for p in test if p["rate_bytes"] is not None and p[METRIC] is not None]
    da = [p[METRIC] for p in ru]; db = [p[METRIC] for p in tu]
    try:
        lo, hi = bdrate.common_range(da, db)
        bd = bdrate.bd_rate_template([p["rate_bytes"] for p in ru], da, [p["rate_bytes"] for p in tu], db)
    except (bdrate.NoOverlap, ZeroDivisionError):
        lo = hi = bd = None
    mono = not (analyze.check_curve(ref, METRIC)[1] or analyze.check_curve(test, METRIC)[1])

    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    if lo is not None:
        ax.axhspan(lo, hi, color="#eeeeee", lw=0, zorder=0, label="faixa comum de qualidade")
    for pts, col, lbl in ((ru, analyze.C_REF, ref_lbl), (tu, analyze.C_TEST, test_lbl)):
        r = np.array([p["rate_bytes"] for p in pts]); d = np.array([p[METRIC] for p in pts])
        g = np.linspace(d.min(), d.max(), 400)
        lr = np.array(bdrate.template_curve(list(r), list(d), list(g)))
        ax.plot(10 ** lr, g, color=col, lw=2, zorder=2, ls="-" if mono else "--", label=lbl)
        inside = (d >= lo) & (d <= hi) if lo is not None else np.zeros(len(d), bool)
        ax.plot(r[inside], d[inside], "o", ms=7, color=col, mec="white", mew=1.5, zorder=3)
        ax.plot(r[~inside], d[~inside], "o", ms=7, mfc="white", mec=col, mew=1.8, zorder=3)
    if ru:   # último ponto de taxa da referência: onde a faixa comum termina
        last = max(ru, key=lambda p: p["rate_bytes"])
        ax.annotate(str(last["rate_param_value"]), (last["rate_bytes"], last[METRIC]),
                    xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color=analyze.INK2)
    alld = da + db
    pad = 0.04 * (max(alld) - min(alld))
    ax.set_ylim(min(alld) - pad, max(alld) + pad)   # cobre as duas curvas inteiras
    ax.set_xscale("log")
    fmt = FuncFormatter(lambda v, _: f"{v / 1e6:g}")
    ax.xaxis.set_major_formatter(fmt); ax.xaxis.set_minor_formatter(fmt)
    ax.set_xlabel("taxa (10⁶ bytes, escala log)", fontsize=9.5, color=analyze.INK2)
    ax.set_ylabel("RGB-PSNR (dB)", fontsize=9.5, color=analyze.INK2)
    ttl = f"{scene} ({frame})"
    if bd is not None:
        ttl += f" · BD-rate RGB-PSNR {100 * bd:+.2f}%" + ("" if mono else " (curva não monotônica)")
    elif lo is None:
        ttl += " · sem faixa comum: BD-rate não calculável"
    ax.set_title(ttl, fontsize=10.5, color=analyze.INK, loc="left")
    ax.grid(True, which="major", color=analyze.GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bdbdbd")
    ax.tick_params(which="both", colors=analyze.INK2, labelsize=8.5)
    leg = ax.legend(frameon=False, fontsize=8, loc="upper left",
                    title=f"métrica mpeg-gsc-metrics {mver} · marcador vazio: fora da faixa comum",
                    title_fontsize=7.5)
    leg._legend_box.align = "left"
    fig.tight_layout()
    fig.savefig(path.with_suffix(".png"), dpi=200)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)
    return bd


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--config", type=Path, default=FW / "configs/analysis.json")
    ap.add_argument("--comparison", default="principal_1F-C2")
    ap.add_argument("--pos-csv", type=Path, help="R_pos por ponto (CSV da T8), necessário para o teto")
    a = ap.parse_args()
    cfg = json.loads(a.config.read_text())
    scenes_cfg = json.loads((FW / "configs/scenes.json").read_text())
    comp = next(c for c in cfg["comparisons"] if c["name"] == a.comparison)
    t, ref = comp["tested"], comp["reference"]
    rows_ = analyze.load_rows(a.csv)
    if a.pos_csv:
        analyze.merge_pos_csv(rows_, a.pos_csv)
    C = analyze.curves(rows_)
    common = sorted({(sc, fr) for (s, sc, fr) in C if s == t} & {(sc, fr) for (s, sc, fr) in C if s == ref})
    if comp.get("tested_rate") == "sem_posicao":   # teto da geometria: R' = R_total − R_pos no testado
        for sc, fr in list(common):
            pts = C[(t, sc, fr)]
            if any(p.get("rate_pos_bytes") is None for p in pts):
                print(f"AVISO: {sc} sem R_pos; fora do teto", file=sys.stderr)
                common.remove((sc, fr))
                continue
            C[(t, sc, fr)] = sorted([dict(p, rate_bytes=p["rate_bytes"] - p["rate_pos_bytes"]) for p in pts],
                                    key=lambda p: p["rate_bytes"])
    figdir = a.out / "figuras_resultados"
    figdir.mkdir(parents=True, exist_ok=True)

    all_t = [p for k in common for p in C[(t, *k)]]
    all_r = [p for k in common for p in C[(ref, *k)]]
    t_lbl, r_lbl = config_label(cfg, t, all_t), config_label(cfg, ref, all_r)
    mver = metric_version(all_t + all_r)

    per_class = defaultdict(lambda: defaultdict(list))
    excluded = []
    for sc, fr in common:
        rd_figure(figdir / f"rd_{sc}", sc, fr, r_lbl, t_lbl, C[(ref, sc, fr)], C[(t, sc, fr)], mver)
        cls = scenes_cfg.get(sc, {}).get("classe")
        for met in cfg["metrics"]:
            res = analyze.bd_one(C[(ref, sc, fr)], C[(t, sc, fr)], met, cfg)
            if res["bd_template"] is not None and res["status"] in ("OK", "POUCA_SOBREPOSICAO"):
                per_class[cls][met].append((sc, res["bd_template"], res["status"]))
            else:
                per_class[cls].setdefault(met, [])
                excluded.append(f"{sc} {cfg['metrics'][met]} ({res['status']})")
                print(f"AVISO: {sc} {met} fora da média ({res['status']})", file=sys.stderr)

    mets = list(cfg["metrics"])
    rows = []
    sens = cfg.get("sensitivity_exclude", {})
    groups = []
    for cls in ("forward_facing", "object_centric"):
        if cls in per_class:
            groups.append((CLASSES[cls], cls, None))
            for sx in sens:
                if any(x[0] == sx for m in mets for x in per_class[cls][m]):
                    groups.append((f"{CLASSES[cls]} sem {sx} (sensibilidade)", cls, sx))
    for label, cls, sx in groups:
        r = {"classe": label}
        for m in mets:
            v = [x for x in per_class[cls][m] if x[0] != sx]
            r[m] = sum(x[1] for x in v) / len(v) if v else None
            r[f"{m}_n"] = len(v)
        r["sequencias"] = " ".join(sorted({x[0] for m in mets for x in per_class[cls][m] if x[0] != sx}))
        r["com_pouca_sobreposicao"] = " ".join(sorted({f"{x[0]}:{cfg['metrics'][m]}" for m in mets
                                                       for x in per_class[cls][m] if x[2] != "OK" and x[0] != sx}))
        rows.append(r)
    cols = ["classe"] + [c for m in mets for c in (m, f"{m}_n")] + ["sequencias", "com_pouca_sobreposicao"]
    with open(a.out / "medias_por_classe.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(r[k]) if isinstance(r[k], float) else ("" if r[k] is None else r[k])) for k in cols})
    md = [f"# Médias de BD-rate por classe ({a.comparison}: {t} × {ref})", "",
          f"Média aritmética dos BD-rates por sequência (porte do bdRateExtend), por classe, como o Summary "
          f"do WG7N1646. Fonte: {a.csv}. Positivo: {t} gasta mais bytes que {ref} na mesma qualidade.", "",
          "| classe | " + " | ".join(cfg["metrics"][m] for m in mets) + " | sequências |",
          "|---|" + "---|" * (len(mets) + 1)]
    for r in rows:
        md.append(f"| {r['classe']} | " + " | ".join(
            (f"{100 * r[m]:+.2f}% (n={r[m + '_n']})" if r[m] is not None else "—") for m in mets)
            + f" | {r['sequencias']} |")
    md += ["", ("Fora das médias, pelos critérios de 07/12 (curva não monotônica ou sem faixa comum) ou por versões misturadas: "
                + "; ".join(excluded) + ". Qualquer outra exclusão exige revisão declarada.") if excluded
           else "Nenhuma sequência ficou fora das médias."]
    for sx, why in sens.items():
        if not any(sx in r["classe"] for r in rows) and any(sx in e for e in excluded):
            md += ["", f"Sensibilidade sem {sx}: não há linha separada, porque {sx} já está fora das médias "
                   f"(sem faixa comum de qualidade, critério de 07/12). Causa provável: {why}."]
        if any(sx in r["classe"] for r in rows):
            md += ["", f"Sensibilidade: as linhas \"sem {sx}\" repetem a média sem essa sequência. Causa: {why}. "
                   "O resultado principal é por sequência; a média com todas é a de referência."]
    warn = [r["com_pouca_sobreposicao"] for r in rows if r["com_pouca_sobreposicao"]]
    if warn:
        md += ["", "Entram na média com AVISO de pouca sobreposição: " + " ".join(warn) + "."]
    (a.out / "medias_por_classe.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\n-> {figdir}/, {a.out}/medias_por_classe.csv e .md", file=sys.stderr)


if __name__ == "__main__":
    main()
