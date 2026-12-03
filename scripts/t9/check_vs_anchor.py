#!/usr/bin/env python3
"""T9 p7: confere os pontos do V-PCC em results/vpcc/ contra o anchor publicado
(ctc/anchor_results/VPCC-GS.csv do TMC2 release-28.0) e faz a checagem de sanidade da série.

Para cada cena e ponto: bytes do .bin (eval/metrics.json) x total_Byte do CSV; RGB/YUV-PSNR do
evaluate.py x CSV; framework_dirty; monotonicidade da curva; tempos brutos do run.json (informativos).
Só lê e compara: não muda nenhum ponto nem critério.
"""
import argparse, csv, hashlib, json, os, sys
from pathlib import Path

HOME = Path.home()
RATES = ['r01', 'r02', 'r03', 'r04', 'r05']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scenes', nargs='+')
    ap.add_argument('--tmc2', type=Path, default=HOME / 'mpeg/methods/tmc2')
    ap.add_argument('--results_root', type=Path, default=HOME / 'mpeg/results')
    ap.add_argument('-o', '--out', type=Path)
    a = ap.parse_args()
    csv_path = a.tmc2 / 'ctc/anchor_results/VPCC-GS.csv'
    raw = csv_path.read_bytes()
    rows = list(csv.DictReader(raw.decode().splitlines(), skipinitialspace=True))
    scenes_cfg = json.loads((Path(__file__).resolve().parents[2] / 'configs/scenes.json').read_text())

    report = dict(csv=str(csv_path), csv_sha256=hashlib.sha256(raw).hexdigest(), scenes={})
    print('| Cena | Ponto | Bytes medidos | Bytes CSV | Δ bytes | RGB medido | ΔRGB (dB) | YUV medido | ΔYUV (dB) | dirty | encode parede/CPU (s) |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    for s in a.scenes:
        frame = scenes_cfg[s]['frame']
        anc = {r['rate']: r for r in rows if r['length'] == '1F' and r['seq'] == s}
        pts, prev = [], None
        for rt in RATES:
            pt = a.results_root / 'vpcc' / s / frame / rt
            met = json.loads((pt / 'eval/metrics.json').read_text())
            man = json.loads((pt / 'manifest.json').read_text())
            run = json.loads((pt / 'run.json').read_text())
            b, rgb, yuv = met['rate_bytes'], met['metrics']['psnr_rgb_avg'], met['metrics']['psnr_yuv_avg']
            c = anc.get(rt)
            cb = int(float(c['total_Byte'])) if c else None
            crgb = float(c['RGB-PSNR']) if c else None
            cyuv = float(c['YUV-PSNR']) if c else None
            enc = run['stages']['encode']
            x = dict(rate=rt, bytes=b, csv_bytes=cb, dbytes=(b - cb) if c else None,
                     rgb=rgb, drgb=(rgb - crgb) if c else None, yuv=yuv, dyuv=(yuv - cyuv) if c else None,
                     bitstream_md5=run['bitstream_md5'], dirty=man['env']['framework_dirty'],
                     framework_commit=man['env']['framework_commit'], metric_threads=met.get('metric_threads'),
                     monotonic=(prev is None or (b > prev['bytes'] and rgb > prev['rgb'] and yuv > prev['yuv'])),
                     enc_wall_s=enc['wall_s'], enc_cpu_s=enc['cpu_user_s'] + enc['cpu_sys_s'],
                     enc_max_rss_kb=enc['max_rss_kb'], dec_wall_s=run['stages']['decode']['wall_s'],
                     metric_s=met.get('metrics_seconds'))
            pts.append(x); prev = x
            f = lambda v, fmt: format(v, fmt) if v is not None else 'sem linha no CSV'
            print(f"| {s} | {rt} | {b} | {cb if c else '-'} | {f(x['dbytes'], '+d')} | {rgb:.12f} | {f(x['drgb'], '+.2e')} | "
                  f"{yuv:.12f} | {f(x['dyuv'], '+.2e')} | {x['dirty']} | {enc['wall_s']:.1f}/{x['enc_cpu_s']:.1f} |")
        report['scenes'][s] = pts
    allp = [x for v in report['scenes'].values() for x in v]
    with_csv = [x for x in allp if x['csv_bytes'] is not None]
    summ = dict(n=len(allp), n_in_csv=len(with_csv),
                bytes_equal=sum(x['dbytes'] == 0 for x in with_csv),
                rgb_equal=sum(x['drgb'] == 0 for x in with_csv),
                max_abs_dyuv=max((abs(x['dyuv']) for x in with_csv), default=None),
                all_clean=all(x['dirty'] is False for x in allp),
                all_monotonic=all(x['monotonic'] for x in allp))
    report['summary'] = summ
    print('\n' + json.dumps(summ, indent=1))
    if a.out:
        a.out.write_text(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
