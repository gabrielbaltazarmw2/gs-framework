#!/usr/bin/env python3
"""T9 p5: compara a reproducao do anchor V-PCC com o VPCC-GS.csv pelo
criterio D1 (fixado em 30/11, antes do resultado):
 (a) bytes do bitstream iguais nos 5 pontos -> reproduzido;
 (b) senao, |dtaxa| <= 0,1% e |dPSNR| <= 0,01 dB (RGB e YUV) nos 5 -> reproduzido
     com diferenca de plataforma;
 (c) fora disso -> nao reproduzido.
Taxa medida = tamanho do .bin (unico arquivo que o decoder le).
PSNR medido = linhas 'Psnr RGB (avg)' e 'Psnr YUV (avg)' do .metric do PLY
DECODIFICADO (mesmo parse do ctc/gsc_parse_vpcc_results.py).
"""
import argparse, hashlib, json, os, sys

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def read_metric(p):
    m = {}
    for line in open(p):
        if line.startswith("Psnr RGB (avg)"):
            m["RGB"] = line.split()[-1]
        elif line.startswith("Psnr YUV (avg)"):
            m["YUV"] = line.split()[-1]
    if set(m) != {"RGB", "YUV"}:
        sys.exit(f"PSNR nao encontrado em {p}")
    return m

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anchor", required=True, help="JSON do extract_anchor.py")
    ap.add_argument("--out_dir", default=os.path.expanduser("~/mpeg/scratch/t9_repro"))
    ap.add_argument("--frame", type=int, default=81)
    ap.add_argument("-o", "--out", required=True, help="JSON de saida")
    a = ap.parse_args()
    anc = json.load(open(a.anchor))
    seq, L = anc["sequence"], anc["length"]
    fid = f"{a.frame:04d}"
    rows, all_bytes_eq, all_b = [], True, True
    for r, p in anc["points"].items():
        d = os.path.join(a.out_dir, L, seq, r)
        base = f"{L}_{seq}_{r}"
        binp = os.path.join(d, base + ".bin")
        decp = os.path.join(d, "plys", f"{base}_{fid}.decoded.ply")
        met = read_metric(os.path.join(d, "metrics", f"{base}_{fid}.decoded.ply.metric"))
        nb = os.path.getsize(binp)
        ab = float(p["total_Byte"])
        if ab != int(ab):
            sys.exit(f"total_Byte nao inteiro no CSV: {p['total_Byte']}")
        ab = int(ab)
        dpct = 100.0 * (nb - ab) / ab
        drgb = float(met["RGB"]) - float(p["RGB-PSNR"])
        dyuv = float(met["YUV"]) - float(p["YUV-PSNR"])
        eq = nb == ab
        ok_b = abs(dpct) <= 0.1 and abs(drgb) <= 0.01 and abs(dyuv) <= 0.01
        all_bytes_eq &= eq
        all_b &= ok_b
        rows.append(dict(rate=r, bytes_csv=ab, bytes_meas=nb, dbytes=nb - ab,
                         dpct=dpct, rgb_csv=p["RGB-PSNR"], rgb_meas=met["RGB"], drgb=drgb,
                         yuv_csv=p["YUV-PSNR"], yuv_meas=met["YUV"], dyuv=dyuv,
                         bytes_equal=eq, within_b=ok_b,
                         md5_bin=md5(binp), md5_decoded=md5(decp)))
    verdict = "a" if all_bytes_eq else ("b" if all_b else "c")
    json.dump(dict(anchor=anc, rows=rows, verdict=verdict,
                   criterion="D1 (30/11): a=bytes iguais nos 5; b=|dtaxa|<=0,1% e |dPSNR|<=0,01 dB RGB e YUV nos 5; c=fora"),
              open(a.out, "w"), indent=2)
    print("| Ponto | Bytes CSV | Bytes medidos | Δ bytes | Δ% | RGB CSV | RGB medido | ΔRGB (dB) | YUV CSV | YUV medido | ΔYUV (dB) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for x in rows:
        print(f"| {x['rate']} | {x['bytes_csv']} | {x['bytes_meas']} | {x['dbytes']} | {x['dpct']:.4f} | "
              f"{x['rgb_csv']} | {x['rgb_meas']} | {x['drgb']:.2e} | {x['yuv_csv']} | {x['yuv_meas']} | {x['dyuv']:.2e} |")
    print(f"\nVeredito D1: ({verdict})")
    for x in rows:
        print(f"{x['rate']} md5 bin {x['md5_bin']} decoded {x['md5_decoded']}")

if __name__ == "__main__":
    main()
