#!/usr/bin/env python3
"""T9 p3: extrai do ctc/anchor_results/VPCC-GS.csv do TMC2 os pontos de uma
sequencia/comprimento (padrao: manwithfruit_tracked, 1F, r01-r05).

Nada e digitado a mao: os valores saem do CSV, e a saida registra o caminho,
o sha256 do CSV e o commit do repositorio do TMC2. Unidade de total_Byte: bytes.
O CSV nao tem coluna de versao da metrica (registrado na saida).
"""
import argparse, csv, hashlib, json, os, subprocess, sys

COLS = ["total_Byte", "RGB-PSNR", "YUV-PSNR", "YUV-SSIM"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tmc2", default=os.path.expanduser("~/mpeg/methods/tmc2"))
    ap.add_argument("--seq", default="manwithfruit_tracked")
    ap.add_argument("--length", default="1F")
    ap.add_argument("--rates", default="r01,r02,r03,r04,r05")
    ap.add_argument("-o", "--out", required=True, help="JSON de saida")
    a = ap.parse_args()

    path = os.path.join(a.tmc2, "ctc", "anchor_results", "VPCC-GS.csv")
    raw = open(path, "rb").read()
    commit = subprocess.run(["git", "-C", a.tmc2, "rev-parse", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    rows = list(csv.DictReader(raw.decode().splitlines(), skipinitialspace=True))
    want = a.rates.split(",")
    pts = {}
    for r in rows:
        if r["length"] == a.length and r["seq"] == a.seq and r["rate"] in want:
            if r["rate"] in pts:
                sys.exit(f"linha duplicada para {r['rate']}")
            pts[r["rate"]] = {c: r[c] for c in COLS}  # texto exato do CSV
    missing = [x for x in want if x not in pts]
    if missing:
        sys.exit(f"{a.seq} {a.length}: faltam {missing} no CSV")
    out = {
        "source_csv": path,
        "source_csv_sha256": hashlib.sha256(raw).hexdigest(),
        "tmc2_commit": commit,
        "sequence": a.seq, "length": a.length,
        "units": {"total_Byte": "bytes", "RGB-PSNR": "dB", "YUV-PSNR": "dB"},
        "metric_version_in_csv": None,
        "note": "CSV sem coluna de versao da metrica; valores copiados como texto do CSV",
        "points": {k: pts[k] for k in want},
    }
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
    for k in want:
        p = pts[k]
        print(f"{k}  {p['total_Byte']:>12}  RGB {p['RGB-PSNR']}  YUV {p['YUV-PSNR']}")

if __name__ == "__main__":
    main()
