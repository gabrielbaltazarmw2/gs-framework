#!/usr/bin/env python3
"""T4: autoteste do collect.py, bdrate.py e analyze.py com dados sintéticos (env analysis).

Uso: t4_selftest.py [diretório de trabalho]   (padrão: um diretório temporário)
Sai com código 1 se alguma verificação falhar.
"""
import csv, math, random, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bdrate  # noqa: E402

fails = []


def check(cond, msg):
    print(("ok    " if cond else "FALHA ") + msg)
    if not cond:
        fails.append(msg)


# 1) porte do template x scipy em curvas monotônicas aleatórias
random.seed(1)
worst, n = 0.0, 0
for _ in range(3000):
    def cv(k):
        return sorted(random.uniform(1e5, 5e7) for _ in range(k)), \
               sorted(random.uniform(25, 50) for _ in range(k))
    ra, pa = cv(random.choice([4, 5, 6])); rb, pb = cv(random.choice([4, 5, 6]))
    try:
        t = bdrate.bd_rate_template(ra, pa, rb, pb); s = bdrate.bd_rate_scipy(ra, pa, rb, pb)
    except bdrate.NoOverlap:
        continue
    n += 1; worst = max(worst, abs(t - s))
check(worst < 1e-10, f"template = scipy em {n} pares monotônicos (máx. |Δ| = {worst:.1e})")

# 2) resposta conhecida: mesma curva com a taxa multiplicada por f -> BD = f - 1
ra = [3e6, 3.7e6, 4.7e6, 6e6, 9e6]; pa = [30 + 12 * math.log10(r / 1e6) for r in ra]
for f in (0.5, 0.9, 1.3):
    bd = bdrate.bd_rate_template(ra, pa, [r * f for r in ra], pa)
    check(abs(bd - (f - 1)) < 1e-12, f"taxa x{f}: BD {bd:+.12f}")
bd = bdrate.bd_rate_template(ra[::-1] + [None], pa[::-1] + [None], [r * .9 for r in ra], pa)
check(abs(bd + 0.1) < 1e-12, "ordem dos pontos e 6ª linha vazia não mudam o BD")

# 3) não monotônica: template e scipy divergem (o template não zera a derivada)
pb = [33.0, 34.6, 35.9, 35.1, 37.0]; rb = [1.5e6, 2.0e6, 2.8e6, 4.0e6, 6.5e6]
pa2 = [31 + 11 * math.log10(r / 1e6) for r in ra]
t = bdrate.bd_rate_template(ra, pa2, rb, pb); s = bdrate.bd_rate_scipy(ra, pa2, rb, pb)
check(abs(t - s) > 1e-3, f"não monotônica: template {t:+.4f} x scipy {s:+.4f} divergem")

# 4) ponta a ponta com o sintético
work = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="t4_"))
py = sys.executable
subprocess.run([py, HERE / "t4_synthetic.py", work / "res"], check=True, capture_output=True)
c = subprocess.run([py, HERE / "collect.py", "--results", work / "res", "-o", work / "results.csv"],
                   check=True, capture_output=True, text=True)
rows = list(csv.DictReader(open(work / "results.csv")))
check(all(float(r["psnr_rgb_avg"]) > 10 for r in rows), "backup eval_mpeg153/ não foi lido")
check(all(r["ivssim_rgb"] == "" for r in rows), "IVSSIM 0,0 virou célula vazia")
check("NAO AVALIADO" in c.stderr and "flowerdance" in c.stderr, "ponto sem metrics.json reportado")
check({r["series"] for r in rows} >= {"fcgs", "fcgs_colab", "fcgs_t12_mpeg153"},
      "série = pasta de primeiro nível (fcgs_colab separada de fcgs)")
import re as _re
check(not any(_re.search(r"sha256|md5|[0-9a-f]{40}", r["codec_params"] or "") for r in rows)
      and any('"sync_shapes":1' in (r["codec_params"] or "") for r in rows), "codec_params sem hashes (sync_shapes mantido)")
subprocess.run([py, HERE / "analyze.py", work / "results.csv", "--out", work / "out"],
               check=True, capture_output=True)
bd = {(r["comparison"], r["scene"], r["metric"]): r for r in csv.DictReader(open(work / "out/bd_rate.csv"))}
st = lambda comp, sc: bd[(comp, sc, "psnr_rgb_avg")]["status"]
check(abs(float(bd[("teste_pipeline", "breakdance_untracked", "psnr_rgb_avg")]["bd_template"]) + 0.1) < 1e-12,
      "breakdance sintética: BD = −10%")
check(st("principal_1F-C2", "bartender_semitracked") == "OK", "curva normal: OK")
check(st("principal_1F-C2", "manwithfruit_tracked") == "NAO_MONOTONICA", "não monotônica detectada")
check(bd[("principal_1F-C2", "manwithfruit_tracked", "psnr_rgb_avg")]["bd_template"] == "",
      "não monotônica: BD-rate não calculado (critério de 07/12)")
check(st("principal_1F-C2", "bartender_semitracked") == "OK"
      and bd[("principal_1F-C2", "bartender_semitracked", "ssim_avg")]["status"] == "OK", "YUV-SSIM calculado")
check(st("principal_1F-C2", "breakfast_semitracked") == "POUCA_SOBREPOSICAO", "pouca sobreposição detectada")
check(st("principal_1F-C2", "cinema_tracked") == "SEM_SOBREPOSICAO", "sem sobreposição detectada")
check(st("principal_1F-C2", "makeup") == "VERSOES_MISTURADAS", "versões misturadas detectadas")
rep = (work / "out/report.md").read_text()
check("serie_misteriosa | unknown" in rep, "série sem papel reportada")
check(len(list((work / "out/figuras").glob("principal_1F-C2__*.png"))) == 5
      and len(list((work / "out/figuras").glob("teto_geometria__*.png"))) == 2, "uma figura por cena comparada")
check("fcgs.sync_shapes: 1 ✓" in rep and "vpcc.condition: 1F-C2" in rep, "coerência de codec_params por comparação")
check("Resumo: sequência × BD-rate" in rep, "tabela-resumo sequência × BD-rate")
subprocess.run([py, HERE / "analyze.py", work / "results.csv", "--template-csv", work / "tcsv"],
               check=True, capture_output=True)
vp = (work / "tcsv/vpcc.csv").read_text().splitlines()
check(vp[1].split(", ")[2] == "r01" and any(", r05, " in l for l in vp), "export do V-PCC mantém r01..r05")

check(all(r["rate_bytes_listed"] == "" or float(r["rate_bytes_listed"]) == float(r["rate_bytes"]) for r in rows)
      and {r["rate_pos_bytes"] for r in rows if r["scene"] == "bartender_semitracked" and r["series"] == "fcgs"} == {"600000"},
      "R_pos: soma dos xyz_gpcc.bin dos 2 passos; soma de bitstream/ confere")
check("| fcgs | bartender_semitracked | 2 | 600000 | sim ✓" in rep and "| fcgs | breakfast_semitracked | 1 | 900000 a 900001 | NÃO" in rep,
      "R_pos igual nos λ detectado (e a diferença de 1 B também)")
tb = bd[("teto_geometria", "bartender_semitracked", "psnr_rgb_avg")]
check(float(tb["bd_template"]) < float(bd[("principal_1F-C2", "bartender_semitracked", "psnr_rgb_avg")]["bd_template"]),
      "teto: tirar R_pos baixa o BD-rate")
check("BD-rate real (principal_1F-C2) × teto da geometria" in rep and ("teto_geometria", "manwithfruit_tracked", "psnr_rgb_avg") not in bd,
      "relatório real × teto; sequência sem R_pos fica fora do teto")
subprocess.run([py, HERE / "t4_figures.py", work / "results.csv", "--out", work / "fig"],
               check=True, capture_output=True)
subprocess.run([py, HERE / "t4_figures.py", work / "results.csv", "--out", work / "figt", "--comparison", "teto_geometria"],
               check=True, capture_output=True)
mt = list(csv.DictReader(open(work / "figt/medias_por_classe.csv")))
tm = (float(tb["bd_template"]) + float(bd[("teto_geometria", "breakfast_semitracked", "psnr_rgb_avg")]["bd_template"])) / 2
check(len(mt) == 1 and abs(float(mt[0]["psnr_rgb_avg"]) - tm) < 1e-12, "médias do teto usam R' (não a taxa total)")
check(len(list((work / "fig/figuras_resultados").glob("rd_*.png"))) == 5
      and (work / "fig/medias_por_classe.csv").exists(), "figuras de resultados e médias por classe")
print(f"\n{'TUDO OK' if not fails else str(len(fails)) + ' FALHA(S)'} (trabalho em {work})")
sys.exit(1 if fails else 0)
