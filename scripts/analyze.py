#!/usr/bin/env python3
"""T4: curvas RD e BD-rate a partir do results.csv do collect.py.

Ambiente: analysis (numpy, scipy, matplotlib).

BD-rate (decisão de leitura do template, 26/11):
  - valor principal = porte fiel do bdRateExtend do template WG7N1646 (scripts/bdrate.py):
    PCHIP de log10(taxa) em função do PSNR, integrado na faixa comum de PSNR
    [max dos mínimos, min dos máximos], sem extrapolação; sinal negativo quando o
    testado economiza taxa.
  - conferência = scipy PchipInterpolator.integrate; deve coincidir em curva monotônica.
  - curva não monotônica (PSNR não estritamente crescente com a taxa) é DETECTADA e
    REPORTADA. O valor que o template daria aparece, mas fica fora da média válida.
  - média entre sequências = média aritmética, como o Summary. São dadas duas: a do
    template (tudo que dá número) e a válida (sem curvas não monotônicas).

Uso:
  analyze.py results.csv [--config configs/analysis.json] [--out analysis_out]
  analyze.py results.csv --template-csv DIR [--seq-map breakdance_untracked=bartender_tracked]
      escreve, por série, um CSV no formato do VPCC-GS.csv para o gsc_csv2excel.py
      (crosscheck contra o template com os mesmos pontos)
"""
import argparse, csv, fnmatch, json, math, re, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bdrate  # noqa: E402

FW = Path(__file__).resolve().parent.parent
NUM = {"rate_bytes", "n_rate_files", "rate_pos_bytes", "n_pos_files", "rate_bytes_listed", "psnr_rgb_avg", "psnr_yuv_avg", "ssim_avg",
       "chunk_div", "mem_sched", "metric_threads"}

# paleta categórica (skill dataviz, palette.md: slot 1 azul, slot 2 laranja)
C_REF, C_TEST = "#257de0", "#f47230"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


# --------------------------------------------------------------------- leitura
def load_rows(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            for k in NUM:
                if k in r:
                    v = r[k]
                    r[k] = float(v) if v not in ("", None) else None
            rows.append(r)
    return rows


def load_anchor_csv(path, series):
    """Linhas no formato do ctc/anchor_results/VPCC-GS.csv (TMC2) como uma série extra.
    Só 1F. O frame vem do start_frame de configs/scenes.json (frame_0000 se a cena não estiver lá)."""
    scenes = json.loads((FW / "configs/scenes.json").read_text())
    rows = []
    with open(path) as f:
        keys = [k.strip() for k in next(f).split(",")]
        for line in f:
            v = dict(zip(keys, (x.strip() for x in line.split(","))))
            if v["length"] != "1F":
                continue
            sc = v["seq"]
            fr = f"frame_{scenes.get(sc, {}).get('start_frame', 0):04d}"
            g = lambda k: float(v[k]) if v.get(k) not in (None, "") else None
            rows.append({"series": series, "method": "vpcc", "scene": sc, "frame": fr,
                         "point": v["rate"], "rate_param_type": "rate_point",
                         "rate_param_value": v["rate"], "rate_bytes": g("total_Byte"),
                         "rate_source": "anchor_csv", "n_rate_files": None,
                         "psnr_rgb_avg": g("RGB-PSNR"), "psnr_yuv_avg": g("YUV-PSNR"),
                         "ssim_avg": g("YUV-SSIM"), "chunk_div": None, "mem_sched": None,
                         "method_version": None, "metric_threads": None,
                         "tools_version": f"anchor_csv {Path(path).name} (versão da métrica não declarada)",
                         "metrics_path": str(path)})
    return rows


def merge_pos_csv(rows, path, series="fcgs"):
    """R_pos de um CSV da T8 (sequencia, lambda, R_total_bytes, R_pos_bytes) nos pontos da série.
    Confere R_total contra o rate_bytes do results.csv; diferença = erro (nada é misturado)."""
    pos = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            pos[(r["sequencia"], r["lambda"])] = (int(r["R_total_bytes"]), int(r["R_pos_bytes"]))
    n = 0
    for r in rows:
        if r["series"] != series:
            continue
        k = (r["scene"], str(r["rate_param_value"]))
        if k not in pos:
            continue
        tot, rp = pos[k]
        if r["rate_bytes"] is None or int(r["rate_bytes"]) != tot:
            sys.exit(f"{path}: R_total de {k} = {tot} B difere do rate_bytes do results.csv ({r['rate_bytes']})")
        if r.get("rate_pos_bytes") not in (None, rp):
            sys.exit(f"{path}: R_pos de {k} = {rp} B difere da medida do collect ({r['rate_pos_bytes']})")
        r["rate_pos_bytes"], r["rate_bytes_listed"] = rp, tot
        n += 1
    print(f"R_pos de {path}: {n} ponto(s) de {series}, R_total conferido em todos", file=sys.stderr)
    return n


def series_role(cfg, s):
    if s in cfg["series"]:
        return cfg["series"][s]["role"], cfg["series"][s].get("reason", "")
    for pat, why in cfg.get("excluded_series_patterns", {}).items():
        if fnmatch.fnmatch(s, pat):
            return "excluded", why
    return "unknown", "série sem papel em configs/analysis.json"


def curves(rows):
    """{(série, cena, frame): [linhas ordenadas por taxa]}"""
    c = defaultdict(list)
    for r in rows:
        c[(r["series"], r["scene"], r["frame"])].append(r)
    for k in c:
        c[k].sort(key=lambda r: (r["rate_bytes"] is None, r["rate_bytes"] or 0))
    return dict(c)


def check_curve(pts, metric):
    """Problemas de uma curva para uma métrica. Lista vazia = monotônica e completa."""
    issues = []
    usable = [p for p in pts if p["rate_bytes"] is not None and p[metric] is not None]
    if len(usable) < len(pts):
        issues.append(f"{len(pts) - len(usable)} ponto(s) sem taxa ou sem {metric}")
    for a, b in zip(usable, usable[1:]):
        if b["rate_bytes"] == a["rate_bytes"]:
            issues.append(f"taxa repetida {a['point']}={b['point']} ({a['rate_bytes']:.0f} B)")
        elif b[metric] <= a[metric]:
            issues.append(f"{metric} cai: {a['point']} {a[metric]:.6g} -> "
                          f"{b['point']} {b[metric]:.6g} com mais taxa")
    if len(usable) < 2:
        issues.append("menos de 2 pontos")
    return usable, issues


# --------------------------------------------------------------------- BD
def bd_one(ref, test, metric, cfg):
    """BD-rate de test contra ref numa métrica. Devolve dict com tudo que vai ao relatório."""
    ref_u, ref_iss = check_curve(ref, metric)
    test_u, test_iss = check_curve(test, metric)
    out = {"n_ref": len(ref_u), "n_test": len(test_u),
           "ref_issues": ref_iss, "test_issues": test_iss,
           "lo": None, "hi": None, "n_ref_in": None, "n_test_in": None,
           "bd_template": None, "bd_scipy": None, "status": "OK", "notes": [],
           "ref_range": None, "test_range": None}
    if ref_u:
        out["ref_range"] = (min(p[metric] for p in ref_u), max(p[metric] for p in ref_u))
    if test_u:
        out["test_range"] = (min(p[metric] for p in test_u), max(p[metric] for p in test_u))
    if len(ref_u) < 2 or len(test_u) < 2:
        out["status"] = "POUCOS_PONTOS"
        return out
    ra = [p["rate_bytes"] for p in ref_u]; da = [p[metric] for p in ref_u]
    rb = [p["rate_bytes"] for p in test_u]; db = [p[metric] for p in test_u]
    try:
        lo, hi = bdrate.common_range(da, db)
    except bdrate.NoOverlap:
        out["status"] = "SEM_SOBREPOSICAO"
        out["notes"].append("não calculável: sem faixa comum de qualidade")
        if ref_iss or test_iss:
            out["status"] = "SEM_SOBREPOSICAO+NAO_MONOTONICA"
        return out
    out.update(lo=lo, hi=hi,
               n_ref_in=sum(lo <= d <= hi for d in da),
               n_test_in=sum(lo <= d <= hi for d in db),
               ref_frac=(hi - lo) / (max(da) - min(da)),
               test_frac=(hi - lo) / (max(db) - min(db)))
    if ref_iss or test_iss:
        # critério do central (07/12): curva não monotônica em qualquer método -> BD não calculado
        out["status"] = "NAO_MONOTONICA"
        return out
    try:
        out["bd_template"] = bdrate.bd_rate_template(ra, da, rb, db)
    except ZeroDivisionError:
        out["status"] = "ERRO_NUMERICO"
        out["notes"].append("divisão por zero no porte do template (o Summary deixaria a célula vazia)")
        return out
    try:
        out["bd_scipy"] = bdrate.bd_rate_scipy(ra, da, rb, db)
    except ValueError as e:
        out["notes"].append(f"scipy recusou: {e}")
    if out["bd_scipy"] is not None and abs(out["bd_scipy"] - out["bd_template"]) > 1e-9:
        out["status"] = "DIVERGE_SCIPY"
    mp = cfg.get("min_points_in_range", 3)
    if out["status"] == "OK" and min(out["n_ref_in"], out["n_test_in"]) < mp:
        out["status"] = "POUCA_SOBREPOSICAO"
    mx = cfg.get("max_points_template", 6)
    if max(len(ref_u), len(test_u)) > mx:
        out["notes"].append(f"curva com mais de {mx} pontos não cabe no template")
    return out


UNITS = {"psnr_rgb_avg": "dB", "psnr_yuv_avg": "dB", "ssim_avg": ""}


def fmt_rng(r, met="psnr_rgb_avg"):
    if r is None:
        return ""
    d = 3 if UNITS.get(met) == "dB" else 5
    return f"{r[0]:.{d}f}–{r[1]:.{d}f}"


def fmt_pct(x):
    return "" if x is None else f"{100 * x:+.4f}%"


# --------------------------------------------------------------------- figura
def figure(path, title, ref_lbl, test_lbl, ref, test, res_by_metric, cfg):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    mets = list(cfg["metrics"])
    fig, axes = plt.subplots(1, len(mets), figsize=(5.2 * len(mets), 4.2), sharex=True)
    axes = np.atleast_1d(axes)
    for ax, met in zip(axes, mets):
        res = res_by_metric[met]
        if res["lo"] is not None:
            ax.axhspan(res["lo"], res["hi"], color="#f2f2f2", zorder=0, lw=0)
        for pts, col, lbl in ((ref, C_REF, ref_lbl), (test, C_TEST, test_lbl)):
            u = [p for p in pts if p["rate_bytes"] is not None and p[met] is not None]
            if not u:
                continue
            r = np.array([p["rate_bytes"] for p in u]); d = np.array([p[met] for p in u])
            # interpolante do template: log10(taxa) como função do PSNR (domínio do BD)
            if len(u) >= 2:
                g = np.linspace(d.min(), d.max(), 300)
                lr = np.array(bdrate.template_curve(list(r), list(d), list(g)))
                bad = bool(check_curve(pts, met)[1])   # tracejado = curva não monotônica
                ax.plot(10 ** lr / 1e6, g, color=col, lw=2, zorder=2, ls="--" if bad else "-")
            ax.plot(r / 1e6, d, "o", ms=6, color=col, mec="white", mew=1.5, zorder=3, label=lbl)
        ax.set_xscale("log")
        fmt = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")
        ax.xaxis.set_major_formatter(fmt)
        ax.xaxis.set_minor_formatter(fmt)
        ax.set_title(f"{cfg['metrics'][met]}   BD-rate {fmt_pct(res['bd_template']) or '—'}"
                     + ("" if res["status"] == "OK" else f"  [{res['status']}]"),
                     fontsize=10, color=INK, loc="left")
        ax.set_xlabel("taxa (MB = 10⁶ bytes, escala log)", fontsize=9, color=INK2)
        ax.set_ylabel(cfg["metrics"][met] + (f" ({UNITS[met]})" if UNITS.get(met) else ""),
                      fontsize=9, color=INK2)
        ax.grid(True, which="major", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#bdbdbd")
        ax.tick_params(which="both", colors=INK2, labelsize=8.5)
    axes[0].legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.suptitle(title, fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.005, "faixa cinza: faixa comum de PSNR em que o BD integra · linha: interpolante "
             "PCHIP do template (log da taxa em função do PSNR) · tracejado: curva não monotônica",
             fontsize=8, color=INK2, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path.with_suffix(".png"), dpi=160)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)


# --------------------------------------------------------------------- relatório
def analyze(rows, cfg, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / "figuras").mkdir(exist_ok=True)
    C = curves(rows)
    L = []  # linhas do relatório
    w = L.append
    w("# T4: análise RD\n")
    w(f"Pontos lidos: {len(rows)}. Curvas (série × cena × frame): {len(C)}.\n")

    # séries e papéis
    w("## Séries\n")
    w("| série | papel | pontos | cenas | observação |")
    w("|---|---|---|---|---|")
    by_series = defaultdict(list)
    for r in rows:
        by_series[r["series"]].append(r)
    for s in sorted(by_series):
        role, why = series_role(cfg, s)
        sc = sorted({r["scene"] for r in by_series[s]})
        w(f"| {s} | {role} | {len(by_series[s])} | {', '.join(sc)} | {why} |")
    w("")

    # coerência por série (regra de configuração única, D5; uma versão por comparação)
    w("## Coerência\n")
    for s in sorted(by_series):
        rs = by_series[s]
        for k in ("tools_version", "chunk_div", "mem_sched", "method_version"):
            vals = sorted({str(r.get(k)) for r in rs})
            if len(vals) > 1:
                w(f"- AVISO {s}: {k} não é único na série: {', '.join(vals)}")
        src = sorted({r["rate_source"] for r in rs})
        if src != ["measured_bitstream"]:
            w(f"- AVISO {s}: fonte da taxa {', '.join(src)} (esperado só measured_bitstream)")
        nothr = sum(r.get("metric_threads") is None for r in rs)
        if nothr:
            w(f"- AVISO {s}: {nothr} ponto(s) sem metric_threads (avaliados antes de 70a0bfa?)")
    w("")

    # monotonicidade de todas as curvas, inclusive as de cenas e séries excluídas
    w("## Monotonicidade de todas as curvas\n")
    w("Exige PSNR estritamente crescente com a taxa. Vale também para cenas e séries fora da análise.\n")
    w("| série | cena | frame | pontos | métrica | estado |")
    w("|---|---|---|---|---|---|")
    mono = {}
    for (s, sc, fr), pts in sorted(C.items()):
        for met in cfg["metrics"]:
            _, iss = check_curve(pts, met)
            mono[(s, sc, fr, met)] = iss
            w(f"| {s} | {sc} | {fr} | {len(pts)} | {cfg['metrics'][met]} | "
              f"{'monotônica' if not iss else 'NÃO MONOTÔNICA: ' + '; '.join(iss)} |")
    w("")

    # comparações
    bd_rows = []
    excluded_sc = cfg.get("excluded_scenes", {})
    for comp in cfg["comparisons"]:
        t, ref = comp["tested"], comp["reference"]
        w(f"## Comparação {comp['name']}: {t} (testado) × {ref} (referência)\n")
        if comp.get("note"):
            w(f"{comp['note']}.\n")
        keys_t = {(sc, fr) for (s, sc, fr) in C if s == t}
        keys_r = {(sc, fr) for (s, sc, fr) in C if s == ref}
        if not keys_t or not keys_r:
            w(f"Sem pontos: {t} tem {len(keys_t)} cena(s), {ref} tem {len(keys_r)}. Nada calculado.\n")
            continue
        common = sorted(keys_t & keys_r) if comp.get("scenes", "common") == "common" else \
            sorted(k for k in keys_t & keys_r if k[0] in comp["scenes"])
        Cc = C
        if comp.get("tested_rate") == "sem_posicao":
            w("**LIMITE CONTRAFACTUAL, não é um codec:** a taxa do testado é R' = R_total − R_pos em cada "
              "ponto (o stream de posição sai da conta); a referência fica intacta. Mesmo porte e mesmas "
              "regras de faixa comum.\n")
            Cc = dict(C)
            for sc, fr in list(common):
                pts = C[(t, sc, fr)]
                if any(p.get("rate_pos_bytes") is None for p in pts):
                    w(f"- {sc}: sem R_pos em algum ponto; fora do teto")
                    common.remove((sc, fr))
                    continue
                Cc[(t, sc, fr)] = sorted([dict(p, rate_bytes=p["rate_bytes"] - p["rate_pos_bytes"]) for p in pts],
                                         key=lambda p: p["rate_bytes"])
            w("")
        ckeys = cfg.get("coherence_keys", {})
        w("**Coerência nas cenas comparadas** (uma configuração por série, D5; uma versão da métrica):\n")
        for s_ in (t, ref):
            pts_ = [p for sc, fr in common for p in Cc[(s_, sc, fr)]]
            checks = {"method_version": lambda p: p.get("method_version"),
                      "tools_version": lambda p: p.get("tools_version"),
                      "rate_source": lambda p: p.get("rate_source")}
            for k in ckeys.get(s_, []):
                checks[k] = (lambda k: lambda p: json.loads(p.get("codec_params") or "{}").get(k))(k)
            for k, get in checks.items():
                vals = sorted({str(get(p)) for p in pts_})
                w(f"- {s_}.{k}: " + (f"{vals[0]} ✓" if len(vals) == 1 else "AVISO, não é único: " + " | ".join(vals)))
            # n_rate_files é informativo: a taxa é a soma de todos os arquivos em bitstream/ (regra de
            # 5/11), e o número de arquivos pode variar com a cena e o λ (o FCGS grava uma árvore)
            nf = [p.get("n_rate_files") for p in pts_ if p.get("n_rate_files") is not None]
            if nf:
                w(f"- {s_}.n_rate_files (informativo): {int(min(nf))}" +
                  ("" if min(nf) == max(nf) else f" a {int(max(nf))}") + " arquivo(s) somados por ponto")
        w("")
        only = sorted((keys_t ^ keys_r))
        if only:
            w("Cenas só em uma das séries (fora): " + ", ".join(f"{a}/{b}" for a, b in only) + "\n")
        w("| cena | métrica | estado | BD-rate (template) | BD-rate (scipy) | faixa ref | faixa testado | "
          "faixa comum | pontos na faixa ref/test | fração da faixa ref/test | observações |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        summary = []
        per_metric = defaultdict(list)
        for sc, fr in common:
            ref_pts, test_pts = Cc[(ref, sc, fr)], Cc[(t, sc, fr)]
            versions = {r["tools_version"] for r in ref_pts + test_pts}
            res_by = {}
            for met in cfg["metrics"]:
                res = bd_one(ref_pts, test_pts, met, cfg)
                if len(versions) > 1:
                    res["notes"].append("tools_version: " + " | ".join(sorted(map(str, versions))))
                    if not comp.get("allow_mixed_versions"):
                        res["status"] = ("VERSOES_MISTURADAS" if res["status"] == "OK"
                                         else res["status"] + "+VERSOES_MISTURADAS")
                excl = excluded_sc.get(sc)
                res_by[met] = res
                notes = list(res["notes"])
                if res["ref_issues"]:
                    notes.append(f"ref: {'; '.join(res['ref_issues'])}")
                if res["test_issues"]:
                    notes.append(f"testado: {'; '.join(res['test_issues'])}")
                if excl:
                    notes.append(f"cena excluída: {excl}")
                faixa = fmt_rng((res["lo"], res["hi"]) if res["lo"] is not None else None, met)
                pin = "" if res["lo"] is None else f"{res['n_ref_in']}/{res['n_ref']} · {res['n_test_in']}/{res['n_test']}"
                frac = "" if res["lo"] is None else f"{res['ref_frac']:.0%} · {res['test_frac']:.0%}"
                w(f"| {sc} | {cfg['metrics'][met]} | {res['status']}{' (excluída)' if excl else ''} | "
                  f"{fmt_pct(res['bd_template'])} | {fmt_pct(res['bd_scipy'])} | {fmt_rng(res['ref_range'], met)} | "
                  f"{fmt_rng(res['test_range'], met)} | {faixa} | {pin} | {frac} | "
                  f"{'; '.join(notes)} |")
                bd_rows.append({"comparison": comp["name"], "tested": t, "reference": ref,
                                "scene": sc, "frame": fr, "metric": met, "status": res["status"],
                                "excluded_scene": bool(excl),
                                "bd_template": res["bd_template"], "bd_scipy": res["bd_scipy"],
                                "psnr_lo": res["lo"], "psnr_hi": res["hi"],
                                "ref_psnr_min": (res["ref_range"] or (None, None))[0],
                                "ref_psnr_max": (res["ref_range"] or (None, None))[1],
                                "test_psnr_min": (res["test_range"] or (None, None))[0],
                                "test_psnr_max": (res["test_range"] or (None, None))[1],
                                "n_ref": res["n_ref"], "n_test": res["n_test"],
                                "n_ref_in": res["n_ref_in"], "n_test_in": res["n_test_in"]})
                if not excl:
                    per_metric[met].append((sc, res))
            summary.append((sc, fr, res_by))
            figure(out / "figuras" / f"{comp['name']}__{sc}__{fr}",
                   f"{comp['name']} · {sc} {fr}",
                   cfg["series"].get(ref, {}).get("label", ref),
                   cfg["series"].get(t, {}).get("label", t),
                   ref_pts, test_pts, res_by, cfg)
        w("")
        mets = list(cfg["metrics"])
        w("**Resumo: sequência × BD-rate** (porte do template; faixas = mínimo–máximo de cada curva, "
          "PSNR em dB e SSIM sem unidade; pts = pontos ref/testado dentro da faixa comum):\n")
        w("| sequência | " + " | ".join(f"BD {cfg['metrics'][m]}" for m in mets) + " | estado | "
          + " | ".join(f"{cfg['metrics'][m]} ref · testado · comum (pts)" for m in mets) + " |")
        w("|---|" + "---|" * (2 * len(mets) + 1))
        for sc, fr, rb in summary:
            st = sorted({rb[m]["status"] for m in mets})
            rng = [f"{fmt_rng(rb[m]['ref_range'], m)} · {fmt_rng(rb[m]['test_range'], m)} · "
                   f"{fmt_rng((rb[m]['lo'], rb[m]['hi']) if rb[m]['lo'] is not None else None, m)} "
                   + (f"[largura {rb[m]['hi'] - rb[m]['lo']:.{3 if UNITS.get(m) == 'dB' else 5}f}] "
                      if rb[m]['lo'] is not None else "")
                   + f"({rb[m]['n_ref_in'] if rb[m]['n_ref_in'] is not None else '–'}/"
                   f"{rb[m]['n_test_in'] if rb[m]['n_test_in'] is not None else '–'} pts)" for m in mets]
            w(f"| {sc} | " + " | ".join(fmt_pct(rb[m]["bd_template"]) or "—" for m in mets)
              + f" | {', '.join(st)} | " + " | ".join(rng) + " |")
        w("")
        w("**Médias entre cenas** (média aritmética, como o Summary; cenas excluídas fora):\n")
        for met, lst in per_metric.items():
            tmpl = [r["bd_template"] for _, r in lst if r["bd_template"] is not None
                    and "VERSOES_MISTURADAS" not in r["status"]]
            valid = [r["bd_template"] for _, r in lst if r["status"] in ("OK", "POUCA_SOBREPOSICAO")]
            left = [f"{sc} ({r['status']})" for sc, r in lst if r["status"] not in ("OK", "POUCA_SOBREPOSICAO")]
            mt = fmt_pct(sum(tmpl) / len(tmpl)) if tmpl else "—"
            mv = fmt_pct(sum(valid) / len(valid)) if valid else "—"
            warn = [sc for sc, r in lst if r["status"] == "POUCA_SOBREPOSICAO"]
            w(f"- {cfg['metrics'][met]}: média válida {mv} sobre {len(valid)} cena(s)"
              + (f" (com AVISO de pouca sobreposição: {', '.join(warn)})" if warn else "")
              + f"; como o template daria (sem versões misturadas) {mt} sobre {len(tmpl)} cena(s)"
              + (f"; fora da média válida (critérios de 07/12 e versão única da métrica): {', '.join(left)}" if left else
                 "; nenhuma sequência fora da média"))
        w("")

    rate_split_section(rows, cfg, w)
    real_vs_ceiling_section(bd_rows, cfg, w)
    (out / "report.md").write_text("\n".join(L) + "\n")
    cols = ["comparison", "tested", "reference", "scene", "frame", "metric", "status",
            "excluded_scene", "bd_template", "bd_scipy", "psnr_lo", "psnr_hi",
            "ref_psnr_min", "ref_psnr_max", "test_psnr_min", "test_psnr_max",
            "n_ref", "n_test", "n_ref_in", "n_test_in"]
    with open(out / "bd_rate.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in bd_rows:
            wr.writerow({k: ("" if r[k] is None else (repr(r[k]) if isinstance(r[k], float) else r[k]))
                         for k in cols})
    return "\n".join(L)


# --------------------------------------------------------------------- posição e teto
def rate_split_section(rows, cfg, w):
    """R_pos ponto a ponto: igual nos λ de cada sequência? fração R_pos/R_total nos extremos."""
    pos = [r for r in rows if r.get("rate_pos_bytes") is not None]
    if not pos:
        return
    w("## Taxa de posição (R_pos) e de atributos (R_attr = R_total − R_pos)\n")
    w("R_pos = soma dos streams de posição do ponto (no FCGS, os xyz_gpcc.bin, um por passo); o cabeçalho de 3 B "
      "fica em R_attr. Fonte: --pos-csv (CSV da T8, com R_total conferido contra o rate_bytes do results.csv) ou a "
      "medida do collect.py (soma de bitstream/ conferida com o metrics.json).\n")
    w("| série | sequência | passos (arquivos de posição) | R_pos (B) | igual nos λ? | R_pos/R_total em 1e-4 | "
      "R_pos/R_total em 16e-4 | soma conferida |")
    w("|---|---|---|---|---|---|---|---|")
    by = defaultdict(list)
    for r in pos:
        by[(r["series"], r["scene"])].append(r)
    for (s, sc), rs in sorted(by.items()):
        vals = sorted({int(r["rate_pos_bytes"]) for r in rs})
        nfs = sorted({int(r["n_pos_files"]) for r in rs if r.get("n_pos_files") is not None})
        frac = {str(r["rate_param_value"]): r["rate_pos_bytes"] / r["rate_bytes"] for r in rs if r["rate_bytes"]}
        ok = all(r.get("rate_bytes_listed") == r["rate_bytes"] for r in rs)
        rp = f"{vals[0]}" if len(vals) == 1 else f"{vals[0]} a {vals[-1]}"
        f1 = f"{100 * frac['1e-4']:.2f}%" if "1e-4" in frac else "—"
        f16 = f"{100 * frac['16e-4']:.2f}%" if "16e-4" in frac else "—"
        w(f"| {s} | {sc} | {', '.join(map(str, nfs)) or '—'} | {rp} | {'sim ✓' if len(vals) == 1 else 'NÃO'} | "
          f"{f1} | {f16} | {'✓' if ok else 'NÃO: ver o collect'} |")
    w("")


def real_vs_ceiling_section(bd_rows, cfg, w):
    """BD-rate real × teto da geometria, por sequência e por classe; marca a troca de sinal."""
    pairs = [(c["compare_with"], c["name"]) for c in cfg["comparisons"] if c.get("compare_with")]
    if not pairs:
        return
    classes = {k: v.get("classe") for k, v in json.loads((FW / "configs/scenes.json").read_text()).items()}
    valid = ("OK", "POUCA_SOBREPOSICAO")
    for real, ceil in pairs:
        R = {(r["scene"], r["metric"]): r for r in bd_rows if r["comparison"] == real}
        T = {(r["scene"], r["metric"]): r for r in bd_rows if r["comparison"] == ceil}
        if not T:
            continue
        mets = list(cfg["metrics"])
        w(f"## BD-rate real ({real}) × teto da geometria ({ceil})\n")
        w("Teto = limite contrafactual (FCGS sem o stream de posição contra o V-PCC intacto), não um codec. "
          "Ele mede só o custo de TAXA da posição. Leitura: teto negativo → o custo de taxa da posição explica "
          "a perda; teto positivo → o custo de taxa da posição não a explica. A perda por DISTORÇÃO da geometria "
          "(por exemplo, o teto de qualidade por quantização da caixa visto na corsair, T8) não aparece no teto: "
          "teto positivo não quer dizer que a geometria não explica a perda. ⇄ = o sinal muda do real para o teto.\n")
        w("| sequência | classe | " + " | ".join(f"{cfg['metrics'][m]} real → teto" for m in mets)
          + " | faixa comum RGB-PSNR: largura (pts V-PCC/FCGS) |")
        w("|---|---|" + "---|" * (len(mets) + 1))
        acc = defaultdict(lambda: defaultdict(lambda: ([], [])))
        acc_sc = defaultdict(lambda: defaultdict(list))
        for sc in sorted({k[0] for k in T}):
            cells = []
            for m in mets:
                a, b = R.get((sc, m)), T.get((sc, m))
                va = a["bd_template"] if a and a["status"] in valid else None
                vb = b["bd_template"] if b and b["status"] in valid else None
                flip = va is not None and vb is not None and (va > 0) != (vb > 0)
                cells.append(f"{fmt_pct(va) or a and a['status'] or '—'} → {fmt_pct(vb) or b and b['status'] or '—'}"
                             + (" ⇄" if flip else ""))
                if va is not None and vb is not None:
                    acc[classes.get(sc)][m][0].append(va); acc[classes.get(sc)][m][1].append(vb)
                    acc_sc[classes.get(sc)][m].append(sc)
            a0 = R.get((sc, mets[0]))
            wid = (f"{a0['psnr_hi'] - a0['psnr_lo']:.3f} dB ({a0['n_ref_in']}/{a0['n_test_in']})"
                   if a0 and a0.get("psnr_lo") is not None else "sem faixa comum")
            w(f"| {sc} | {classes.get(sc) or '—'} | " + " | ".join(cells) + f" | {wid} |")
        w("")
        out_ = sorted({f"{k[0]} ({k[1]}: real {R[k]['status'] if k in R else 'ausente'}, teto {T[k]['status']})"
                       for k in T if not (k in R and R[k]["status"] in valid and T[k]["status"] in valid)})
        w("**Médias por classe** (média aritmética, como o Summary; só sequências com os dois valores). "
          + ("Fora da média, pelos critérios de 07/12 (curva não monotônica ou sem faixa comum) ou por versões misturadas: " + "; ".join(out_)
             + ". Qualquer outra exclusão exige revisão declarada." if out_ else
             "Nenhuma sequência ficou fora da média.") + "\n")
        w("| classe | " + " | ".join(f"{cfg['metrics'][m]} real → teto" for m in mets) + " |")
        w("|---|" + "---|" * len(mets))
        sens = cfg.get("sensitivity_exclude", {})
        for sc_x in sens:   # mesma média sem a sequência, como análise de sensibilidade
            for cl in list(acc):
                if classes.get(sc_x) == cl and any(sc_x in acc_sc[cl][m] for m in mets):
                    for m in mets:
                        keep = [(x, y) for (x, y), s_ in zip(zip(*acc[cl][m]), acc_sc[cl][m]) if s_ != sc_x]
                        acc[f"{cl} sem {sc_x} (sensibilidade)"][m] = ([x for x, _ in keep], [y for _, y in keep])
        for cl in sorted(acc, key=str):
            cells = []
            for m in mets:
                ra, rb = acc[cl][m]
                if ra:
                    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
                    cells.append(f"{100 * ma:+.2f}% → {100 * mb:+.2f}% (n={len(ra)})" + (" ⇄" if (ma > 0) != (mb > 0) else ""))
                else:
                    cells.append("—")
            w(f"| {cl} | " + " | ".join(cells) + " |")
        for sc_x, why in sens.items():
            if any(str(cl).endswith(f"sem {sc_x} (sensibilidade)") for cl in acc):
                w(f"\nSensibilidade: a linha \"sem {sc_x}\" é a mesma média sem essa sequência. Causa: {why}. "
                  "O resultado principal é por sequência; a média com todas é a de referência.")
            elif any(sc_x == k[0] for k in T):
                w(f"\nSensibilidade sem {sc_x}: não há linha separada, porque {sc_x} já está fora de todas as médias "
                  f"(sem faixa comum de qualidade, critério de 07/12). Causa provável: {why}.")
        w("")


# --------------------------------------------------------------------- export template
def template_csv(rows, outdir, seq_map):
    """Um CSV por série no formato do VPCC-GS.csv (colunas que o gsc_csv2excel.py mapeia).
    Pontos de V-PCC mantêm o próprio rótulo (r01..r05); os demais (λ) viram r01, r02, ... em ordem
    crescente de taxa."""
    outdir.mkdir(parents=True, exist_ok=True)
    C = curves(rows)
    hdr = ["length", "seq", "rate", "total_Byte", "RGB-PSNR", "YUV-PSNR", "YUV-SSIM"]
    files = defaultdict(list)
    for (s, sc, fr), pts in sorted(C.items()):
        if len(pts) > 6:
            print(f"AVISO: {s}/{sc} tem {len(pts)} pontos; o template só lê 6", file=sys.stderr)
        labels = [p["rate_param_value"] for p in pts]
        if not all(re.fullmatch(r"r0[1-6]", str(x)) for x in labels) or len(set(labels)) != len(labels):
            labels = [f"r{i:02d}" for i in range(1, len(pts) + 1)]   # λ: r01.. em ordem crescente de taxa
        for lab, p in zip(labels, pts):
            files[s].append(["1F", seq_map.get(sc, sc), lab, repr(p["rate_bytes"]),
                             repr(p["psnr_rgb_avg"]), repr(p["psnr_yuv_avg"]),
                             "" if p["ssim_avg"] is None else repr(p["ssim_avg"])])
    for s, lines in files.items():
        with open(outdir / f"{s}.csv", "w") as f:
            f.write(", ".join(hdr) + "\n")
            for ln in lines:
                f.write(", ".join(ln) + "\n")
        print(f"{outdir / (s + '.csv')}: {len(lines)} linhas", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv", type=Path)
    ap.add_argument("--config", type=Path, default=FW / "configs/analysis.json")
    ap.add_argument("--out", type=Path, default=Path("analysis_out"))
    ap.add_argument("--template-csv", type=Path, help="exporta CSVs para o gsc_csv2excel.py")
    ap.add_argument("--anchor-csv", action="append", default=[], metavar="CSV:SERIE",
                    help="acrescenta uma série lida de um CSV no formato do VPCC-GS.csv")
    ap.add_argument("--pos-csv", type=Path, help="R_pos por ponto (CSV da T8: sequencia, lambda, R_total_bytes, R_pos_bytes)")
    ap.add_argument("--seq-map", action="append", default=[],
                    help="cena=nome_no_template (a cena não existe no template)")
    a = ap.parse_args()
    rows = load_rows(a.csv)
    if a.pos_csv:
        merge_pos_csv(rows, a.pos_csv)
    for spec in a.anchor_csv:
        path, series = spec.rsplit(":", 1)
        rows += load_anchor_csv(path, series)
    if a.template_csv:
        template_csv(rows, a.template_csv, dict(m.split("=", 1) for m in a.seq_map))
        return
    cfg = json.loads(a.config.read_text())
    print(analyze(rows, cfg, a.out))
    print(f"\n-> {a.out}/report.md, {a.out}/bd_rate.csv, {a.out}/figuras/", file=sys.stderr)


if __name__ == "__main__":
    main()
