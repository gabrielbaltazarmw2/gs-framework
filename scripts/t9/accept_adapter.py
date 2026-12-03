#!/usr/bin/env python3
"""T9 p6: aceite do adapter do V-PCC na manwithfruit_tracked r01-r05.

Critério fixado em 02/12, antes do resultado:
 (1) md5 do bitstream igual ao da reprodução de 01/12 (~/mpeg/scratch/t9_repro/md5.txt);
 (2) taxa registrada = tamanho do .bin (rate_bytes do eval/metrics.json, fonte measured_bitstream,
     um arquivo só, e o mesmo valor no run.json do adapter);
 (3) RGB-PSNR e YUV-PSNR do evaluate.py iguais aos do VPCC-GS.csv (JSON do extract_anchor.py).
     Revisão declarada do central (3/12, 07:45, depois do resultado): RGB idêntico e
     |dYUV| <= 1e-10 dB (ruído numérico; o YUV depende do --threads da métrica). Use --yuv_tol 1e-10;
 (4) framework_dirty = false no manifest.
Só compara; não ajusta nada. Diferença em qualquer ponto -> não aceito, vai ao central.
"""
import argparse, hashlib, json, os, sys
from pathlib import Path

HOME = Path.home()


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--anchor', default=HOME / 'mpeg/scratch/t9_repro/anchor_1F_manwithfruit.json', type=Path)
    ap.add_argument('--repro_md5', default=HOME / 'mpeg/scratch/t9_repro/md5.txt', type=Path)
    ap.add_argument('--results_root', default=HOME / 'mpeg/results', type=Path)
    ap.add_argument('--yuv_tol', type=float, default=0.0,
                    help='tolerância de |dYUV| em dB (0 = critério original; 1e-10 = revisão de 3/12)')
    ap.add_argument('-o', '--out', type=Path, help='JSON de saída')
    a = ap.parse_args()

    anc = json.loads(a.anchor.read_text())
    scene = anc['sequence']
    ref = {}
    for line in a.repro_md5.read_text().splitlines():
        h, path = line.split(maxsplit=1)
        if path.endswith('.bin'):
            ref[Path(path).stem.split('_')[-1]] = h

    rows, ok_all = [], True
    for r, p in anc['points'].items():
        pt = a.results_root / 'vpcc' / scene / 'frame_0081' / r
        man = json.loads((pt / 'manifest.json').read_text())
        run = json.loads((pt / 'run.json').read_text())
        met = json.loads((pt / 'eval' / 'metrics.json').read_text())
        bins = [f for f in (pt / 'bitstream').rglob('*') if f.is_file()]
        bin_md5 = md5(bins[0]) if len(bins) == 1 else None
        size = bins[0].stat().st_size if len(bins) == 1 else None
        rgb, yuv = met['metrics']['psnr_rgb_avg'], met['metrics']['psnr_yuv_avg']
        c1 = bin_md5 == ref.get(r)
        c2 = (len(bins) == 1 and met['rate_source'] == 'measured_bitstream'
              and met['rate_bytes'] == size == run['rate_bytes'])
        c3 = rgb == float(p['RGB-PSNR']) and abs(yuv - float(p['YUV-PSNR'])) <= a.yuv_tol
        c4 = man['env']['framework_dirty'] is False
        ok = c1 and c2 and c3 and c4
        ok_all &= ok
        rows.append(dict(rate=r, md5=bin_md5, md5_ref=ref.get(r), c1=c1,
                         bin_bytes=size, metrics_rate_bytes=met['rate_bytes'], csv_bytes=int(float(p['total_Byte'])), c2=c2,
                         rgb=rgb, rgb_csv=p['RGB-PSNR'], drgb=rgb - float(p['RGB-PSNR']),
                         yuv=yuv, yuv_csv=p['YUV-PSNR'], dyuv=yuv - float(p['YUV-PSNR']), c3=c3,
                         framework_commit=man['env']['framework_commit'], c4=c4,
                         metric_threads=met.get('metric_threads'), tools_version=met.get('tools_version')))

    print('| Ponto | md5 .bin (1) | bytes .bin = taxa (2) | ΔRGB (dB) | ΔYUV (dB) | PSNR (3) | dirty (4) |')
    print('|---|---|---|---|---|---|---|')
    for x in rows:
        f = lambda b: '✓' if b else '✗'
        print(f"| {x['rate']} | {x['md5'][:8] if x['md5'] else '-'}… {f(x['c1'])} | {x['bin_bytes']} {f(x['c2'])} | "
              f"{x['drgb']:+.2e} | {x['dyuv']:+.2e} | {f(x['c3'])} | {f(x['c4'])} |")
    print(f'\nAceite do adapter (|dYUV| <= {a.yuv_tol:g} dB): {"ACEITO" if ok_all else "NÃO ACEITO"}')
    if a.out:
        a.out.write_text(json.dumps(dict(accepted=ok_all, rows=rows,
                                         criterion='02/12: (1) md5 = 01/12; (2) taxa = .bin; (3) PSNR evaluate.py = CSV; (4) framework_dirty=false',
                                         yuv_tol=a.yuv_tol),
                                    indent=2, ensure_ascii=False))
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
