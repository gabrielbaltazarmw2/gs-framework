#!/usr/bin/env python3
"""T4: junta os eval/metrics.json de results/ num CSV longo (uma linha por ponto).

Só Python padrão. Não calcula nada: copia valores com precisão total e diz de onde vieram.

Regras (documento de estado):
  - A série é a pasta de primeiro nível em results/, não o campo method
    (decisão "Identificação da série nos resultados").
  - Lê só <ponto>/eval/metrics.json; backups em eval_mpeg153/ nunca são lidos.
  - Taxa em bytes; nada em MB aqui (a conversão fica no analyze.py).
  - codec_params do manifest vai em JSON na coluna codec_params, SEM hashes (strip_hashes, 09/12); chunk_div, mem_sched
    e sync_shapes (FCGS) também em colunas próprias.
  - rate_pos_bytes: soma dos streams de posição (POS_FILES, por método); rate_bytes_listed:
    soma de bitstream/ refeita aqui, conferida contra o rate_bytes do metrics.json.
  - IVSSIM igual a 0,0 conta como ausente: célula vazia (decisão de 26/11).
  - Papel de cada série (testada, referência, excluída) fica em configs/analysis.json,
    não neste CSV.

Uso:
  collect.py                       results/ de configs/paths.json (ou de GSC_PATHS)
  collect.py --results DIR         outra raiz (ex.: dados sintéticos de teste)
  collect.py -o results.csv        saída (padrão: results.csv no diretório atual)
"""
import argparse, csv, json, math, os, re, sys
from pathlib import Path

FW = Path(__file__).resolve().parent.parent

FIXED = ["series", "method", "scene", "frame", "point",
         "rate_param_type", "rate_param_value",
         "rate_bytes", "rate_source", "n_rate_files",
         "rate_pos_bytes", "n_pos_files", "rate_bytes_listed",
         "psnr_rgb_avg", "psnr_yuv_avg"]
# demais métricas do metrics.json (chaves de evaluate.parse_metrics), achatadas
SCALARS = ["om_psnr_rgb_avg", "om_psnr_yuv_avg", "ssim_avg",
           "ivssim_rgb", "ivssim_yuv", "occupancy_pct"]
TRIPLES = {"psnr_rgb": ["r", "g", "b"], "psnr_yuv": ["y", "u", "v"]}
FLAT = SCALARS + [f"{k}_{c}" for k, cs in TRIPLES.items() for c in cs]
PROV = ["method_version", "chunk_div", "mem_sched", "sync_shapes", "codec_params",
        "tools_version", "metric_threads", "metrics_seconds", "evaluated_at",
        "metrics_path"]
COLUMNS = FIXED + FLAT + PROV
IVSSIM = {"ivssim_rgb", "ivssim_yuv"}
# streams de posição por método, pelo nome do arquivo dentro de bitstream/ (T4, 08/12).
# FCGS 31e59a46: um xyz_gpcc.bin por passo de até 1e6 Gaussianos (FCGS_model.compress, linha 347),
# com 24 B de cabeçalho (mínimo e máximo, float32) + o bitstream do G-PCC (gpcc_utils.py:182-188).
# Os geo_q*.b do FCGS são opacidade, escala e rotação (atributos), não posição.
POS_FILES = {"fcgs": {"xyz_gpcc.bin"}}


HASH_KEY = re.compile(r"(^|_)(sha\d*|md5|hash|commit)($|_)", re.I)   # sync_shapes fica
HEX = re.compile(r"^[0-9a-fA-F]{32,}$")


def strip_hashes(x):
    """codec_params sem hashes (central, 09/12: hashes dos manifests não vão ao repositório público até a
    pendência de metadados). Sai toda chave com sha/md5/hash/commit no nome e todo valor que seja uma
    sequência hexadecimal de 32 ou mais dígitos; dicionários que ficarem vazios também saem."""
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if HASH_KEY.search(str(k)):
                continue
            v = strip_hashes(v)
            if v == {} or (isinstance(v, str) and HEX.match(v)):
                continue
            out[k] = v
        return out
    if isinstance(x, list):
        return [strip_hashes(v) for v in x if not (isinstance(v, str) and HEX.match(v))]
    return x


def results_root():
    paths = Path(os.environ.get("GSC_PATHS", FW / "configs/paths.json")).expanduser()
    if not paths.is_absolute():
        paths = FW / paths
    return Path(json.loads(paths.read_text())["results"]).expanduser()


def cell(v):
    """Valor para o CSV: None/NaN -> vazio; float com repr (ida e volta exata)."""
    if v is None:
        return ""
    if isinstance(v, float):
        return "" if math.isnan(v) else repr(v)
    return str(v)


def row_for(point, root):
    mj = point / "eval" / "metrics.json"
    m = json.loads(mj.read_text())
    man = json.loads((point / "manifest.json").read_text())
    rel = point.relative_to(root)
    series = rel.parts[0]
    met = m.get("metrics") or {}
    rp = m.get("rate_param") or {}
    cp = man.get("codec_params") or {}
    notes = []
    r = {
        "series": series, "method": m.get("method"), "scene": m.get("scene"),
        "frame": m.get("frame"), "point": point.name,
        "rate_param_type": rp.get("type"), "rate_param_value": rp.get("value"),
        "rate_bytes": m.get("rate_bytes"), "rate_source": m.get("rate_source"),
        "n_rate_files": m.get("n_rate_files"),
        "psnr_rgb_avg": met.get("psnr_rgb_avg"), "psnr_yuv_avg": met.get("psnr_yuv_avg"),
    }
    for k in SCALARS:
        v = met.get(k)
        if k in IVSSIM and v == 0.0:
            v = None
            notes.append(k)
        r[k] = v
    for k, cs in TRIPLES.items():
        vals = met.get(k) or [None] * len(cs)
        for c, v in zip(cs, vals):
            r[f"{k}_{c}"] = v
    r.update({
        "method_version": man.get("method_version"),
        "chunk_div": cp.get("chunk_div"), "mem_sched": cp.get("mem_sched"),
        "sync_shapes": cp.get("sync_shapes"),
        "codec_params": json.dumps(strip_hashes(cp), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                        if cp else None,
        "tools_version": m.get("tools_version"),
        "metric_threads": m.get("metric_threads"),
        "metrics_seconds": m.get("metrics_seconds"),
        "evaluated_at": m.get("evaluated_at"),
        "metrics_path": str(rel / "eval" / "metrics.json"),
    })
    # coerência: caminho x conteúdo
    # taxa de posição e soma conferida, a partir dos arquivos de bitstream/ (mesma lista do evaluate.py)
    bs = point / "bitstream"
    files = [f for f in bs.rglob("*") if f.is_file()] if bs.is_dir() else []
    r["rate_bytes_listed"] = sum(f.stat().st_size for f in files) if files else None
    pos = POS_FILES.get(r["method"])
    if pos is not None and files:
        pf = [f for f in files if f.name in pos]
        r["rate_pos_bytes"], r["n_pos_files"] = sum(f.stat().st_size for f in pf), len(pf)
        if not pf:
            notes.append("nenhum stream de posição em bitstream/")
    else:
        r["rate_pos_bytes"] = r["n_pos_files"] = None
    if r["rate_bytes_listed"] is not None and r["rate_bytes"] is not None \
            and r["rate_bytes_listed"] != r["rate_bytes"]:
        notes.append(f"bitstream/ soma {r['rate_bytes_listed']} B, metrics.json diz {r['rate_bytes']} B")
    for key, idx in (("scene", 1), ("frame", 2)):
        if r[key] != rel.parts[idx]:
            notes.append(f"{key}={r[key]!r} difere da pasta {rel.parts[idx]!r}")
    return r, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", type=Path, help="raiz dos resultados (padrão: paths.json)")
    ap.add_argument("-o", "--out", type=Path, default=Path("results.csv"))
    a = ap.parse_args()
    root = (a.results or results_root()).expanduser().resolve()
    points = sorted(p.parent for p in root.glob("*/*/*/*/manifest.json"))
    if not points:
        sys.exit(f"nenhum ponto em {root}")

    rows, missing, ivssim_zero, problems = [], [], 0, []
    for pt in points:
        if not (pt / "eval" / "metrics.json").exists():
            missing.append(pt.relative_to(root))
            continue
        r, notes = row_for(pt, root)
        ivssim_zero += sum(n in IVSSIM for n in notes)
        problems += [f"{r['metrics_path']}: {n}" for n in notes if n not in IVSSIM]
        for k in ("rate_bytes", "psnr_rgb_avg", "psnr_yuv_avg"):
            if r[k] is None:
                problems.append(f"{r['metrics_path']}: {k} ausente")
        rows.append(r)

    rows.sort(key=lambda r: (r["series"], r["scene"], r["frame"],
                             r["rate_bytes"] if r["rate_bytes"] is not None else -1, r["point"]))
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: cell(r[k]) for k in COLUMNS})

    # resumo por série (stderr, para não misturar com o CSV quando -o -)
    by = {}
    for r in rows:
        by.setdefault(r["series"], set()).add(r["scene"])
    print(f"{len(rows)} pontos de {root} -> {a.out}", file=sys.stderr)
    for s in sorted(by):
        n = sum(r["series"] == s for r in rows)
        print(f"  {s:<28} {n:>3} pontos, cenas: {', '.join(sorted(by[s]))}", file=sys.stderr)
    if ivssim_zero:
        print(f"  IVSSIM 0,0 tratado como ausente em {ivssim_zero} campos", file=sys.stderr)
    for m in missing:
        print(f"  NAO AVALIADO (sem eval/metrics.json): {m}", file=sys.stderr)
    for p in problems:
        print(f"  AVISO: {p}", file=sys.stderr)


if __name__ == "__main__":
    main()
