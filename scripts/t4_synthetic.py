#!/usr/bin/env python3
"""T4: resultados sintéticos no layout do contrato (results/<série>/<cena>/<frame>/<ponto>/)
para testar collect.py e analyze.py sem a workstation. Nenhum número daqui é resultado.

Cria os casos: curva normal, curva não monotônica, pouca sobreposição, sem sobreposição,
IVSSIM 0,0, ponto sem eval/metrics.json, backup eval_mpeg153/ (não pode ser lido),
série do teste de versão (*_t12_mpeg153), série sem papel e versão de ferramenta misturada.
O metrics.json segue o esquema de evaluate.py (commit 70a0bfa).

Caso de resposta conhecida: na breakdance, o FCGS sintético tem exatamente o PSNR do
GSCS com 0,9 vezes a taxa, então o BD-rate tem de ser −10% (o log da taxa só desloca).
"""
import json, math, sys
from pathlib import Path

TOOLS = "release_mpeg156 (metrics c58059e8, tools fc83aae3), gcc 15.2.0, cpu_only"
LMDS = ["1e-4", "2e-4", "4e-4", "8e-4", "16e-4"]


def psnr_of(rate, a, b):
    """Curva RD suave e crescente: PSNR = a + b·log10(taxa em MB)."""
    return a + b * math.log10(rate / 1e6)


def point(root, series, method, scene, frame, name, rp, rate, rgb, yuv, *,
          ivssim=0.0, tools=TOOLS, threads=21, chunk_div=4, mem_sched=2, evaluate=True,
          backup=False, pos=None):
    d = root / series / scene / frame / name
    (d / "eval").mkdir(parents=True, exist_ok=True)
    man = {"method": method, "method_version": "31e59a46", "scene": scene, "frame": frame,
           "rate_param": rp, "rate_source": "measured_bitstream"}
    if method == "fcgs":
        man["codec_params"] = {"chunk_div": chunk_div, "determ": 1, "mem_sched": mem_sched,
                              "sync_shapes": 1}
    elif method == "vpcc":
        man["codec_params"] = {"condition": "1F-C2 (WG 7 N1646, D4)", "profile": "HM Main 10 (HM-18.0)",
                               "cfg": {"cfg/gs4/gs-ctc-anchor.cfg": "0" * 64},
                               "importance": {"commit": "1" * 40, "scores_sha256": "2" * 64, "threads": 2}}
    (d / "manifest.json").write_text(json.dumps(man, indent=2))
    if pos is not None:   # árvore de bitstream como a do FCGS: xyz_gpcc.bin por passo + atributos + cabeçalho
        bs = d / "bitstream" / "lmd"
        sizes = pos if isinstance(pos, list) else [pos]
        for k, sz in enumerate(sizes):
            (bs / str(k)).mkdir(parents=True, exist_ok=True)
            with open(bs / str(k) / "xyz_gpcc.bin", "wb") as f:
                f.truncate(sz)
        with open(bs / "0" / "geo_q_sp0.b", "wb") as f:      # atributo (opacidade/escala/rotação)
            f.truncate(int(rate) - sum(sizes) - 3)
        with open(d / "bitstream" / "fcgs_header.bin", "wb") as f:
            f.truncate(3)
    if not evaluate:
        return
    met = {"psnr_rgb_avg": rgb, "psnr_yuv_avg": yuv,
           "om_psnr_rgb_avg": rgb + 0.5, "om_psnr_yuv_avg": yuv + 0.5,
           "ssim_avg": 1 - 10 ** (-rgb / 20), "ivssim_rgb": ivssim, "ivssim_yuv": ivssim,
           "occupancy_pct": 87.5,
           "psnr_rgb": [rgb - 0.1, rgb, rgb + 0.1], "psnr_yuv": [yuv - 1, yuv + 1, yuv + 2]}
    mj = {"method": method, "scene": scene, "frame": frame, "rate_param": rp,
          "rate_bytes": rate, "rate_MB": rate / 1e6, "rate_MiB": rate / 2**20,
          "rate_source": "measured_bitstream", "n_rate_files": 7,
          "metrics": met, "metrics_seconds": 97.1, "metric_threads": threads,
          "tools_version": tools, "evaluated_at": "2026-11-26T20:00:00"}
    (d / "eval" / "metrics.json").write_text(json.dumps(mj, indent=2))
    if backup:   # backup da 153 com valores absurdos: se o collect ler, o teste acusa
        b = dict(mj, metrics=dict(met, psnr_rgb_avg=1.0, psnr_yuv_avg=1.0))
        (d / "eval_mpeg153").mkdir(exist_ok=True)
        (d / "eval_mpeg153" / "metrics.json").write_text(json.dumps(b))


def curve(root, series, method, scene, frame, rates, a, b, names=None, pos=None, **kw):
    names = names or [f"lmd{l}" for l in LMDS][: len(rates)]
    for i, (nm, r) in enumerate(zip(names, rates)):
        rp = {"type": "lambda", "value": LMDS[i]} if method == "fcgs" else \
             {"type": "rate_point", "value": f"r{i + 1:02d}"}
        rgb = psnr_of(r, a, b)
        pp = pos[i] if isinstance(pos, tuple) else pos
        point(root, series, method, scene, frame, nm, rp, r, rgb, rgb + 3.5, pos=pp, **kw)


def build(root):
    F = "frame_0000"
    ref_rates = [3.0e6, 3.7e6, 4.7e6, 6.0e6, 9.0e6]
    # 1) curva normal + caso de resposta conhecida (−10%)
    curve(root, "gscs_hm", "gscs_hm", "breakdance_untracked", F, ref_rates, 30.0, 12.0,
          names=["rp1", "rp2", "rp3", "rp4", "rp5"])
    for i, r in enumerate(ref_rates):
        rgb = psnr_of(r, 30.0, 12.0)
        point(root, "fcgs", "fcgs", "breakdance_untracked", F, f"lmd{LMDS[i]}",
              {"type": "lambda", "value": LMDS[i]}, r * 0.9, rgb, rgb + 3.5,
              backup=(i == 0))
    # 2) referência V-PCC sintética nas cenas da piloto
    for sc in ("breakfast_semitracked", "bartender_semitracked", "manwithfruit_tracked",
               "cinema_tracked", "makeup"):
        curve(root, "vpcc", "vpcc", sc, F, ref_rates, 31.0, 11.0,
              names=[f"r{i:02d}" for i in range(1, 6)])
    # normal, com IVSSIM 0,0 (padrão)
    curve(root, "fcgs", "fcgs", "bartender_semitracked", F,
          [2.2e6, 2.9e6, 3.8e6, 5.1e6, 7.4e6], 31.4, 11.5, pos=[400000, 200000])
    # 3) pouca sobreposição: o FCGS começa perto do topo do V-PCC
    curve(root, "fcgs", "fcgs", "breakfast_semitracked", F,
          [8.0e6, 11e6, 16e6, 24e6, 40e6], 30.2, 11.0, pos=(900000, 900000, 900001, 900000, 900000))
    # 4) não monotônica (object-centric excluída): PSNR cai no λ mais alto
    rates = [1.5e6, 2.0e6, 2.8e6, 4.0e6, 6.5e6]
    psnr = [33.0, 34.6, 35.9, 35.1, 37.0]
    for i, (r, p) in enumerate(zip(rates, psnr)):
        point(root, "fcgs", "fcgs", "manwithfruit_tracked", F,
              f"lmd{LMDS[i]}", {"type": "lambda", "value": LMDS[i]}, r, p, p + 3.5)
    # 5) sem sobreposição + versão misturada num ponto
    curve(root, "fcgs", "fcgs", "cinema_tracked", F, [40e6, 50e6, 60e6, 70e6, 80e6], 38.0, 10.0)
    # 6) ponto sem avaliação
    point(root, "fcgs", "fcgs", "flowerdance", F, "lmd1e-4", {"type": "lambda", "value": "1e-4"},
          1e6, 30.0, 33.0, evaluate=False)
    # 7) séries que não entram
    curve(root, "fcgs_colab", "fcgs", "breakdance_untracked", F, ref_rates, 30.0, 12.0)
    curve(root, "fcgs_t12_mpeg153", "fcgs", "breakdance_untracked", F, ref_rates[:2], 30.0, 12.0,
          tools="release_mpeg153")
    curve(root, "serie_misteriosa", "fcgs", "breakdance_untracked", F, ref_rates[:3], 30.0, 12.0)
    # 8) versão misturada: curvas normais, mas um ponto do V-PCC avaliado com a 153
    curve(root, "fcgs", "fcgs", "makeup", F, [2.2e6, 2.9e6, 3.8e6, 5.1e6, 7.4e6], 31.4, 11.5)
    mj = root / "vpcc/makeup" / F / "r03/eval/metrics.json"
    j = json.loads(mj.read_text()); j["tools_version"] = "release_mpeg153"
    mj.write_text(json.dumps(j, indent=2))


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "synthetic_results")
    build(root)
    print(f"sintético em {root}")
