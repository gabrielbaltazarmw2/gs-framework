#!/usr/bin/env python3
"""T7 - resumo dos tempos em CSV, sem hashes, para a análise no notebook (central, 09/12 11:05).

Lê só o que já está gravado (nenhum número digitado à mão):
  - results/<ponto>/timing.json das duas séries: piloto (40 pontos, build 26200, 05/12) e
    amostra ampliada (30 pontos, build 26300.9974, 08/12; 2 pontos afetados no grupo do 26300.10248);
  - a ponte em scratch/t7/runs_ponte_0912_timing/ e os mesmos 2 pontos da piloto em results/;
  - os registros brutos da amostra ampliada medidos no build 26300.10248 (rodada 5, repetições e
    a rodada 4 do corsair r05), que ficam como grupo separado, fora das medianas.

Escreve em analysis/t7_0912/: t7_tempos.csv, t7_ponte.csv e t7_build_novo.csv.
Uso: /usr/bin/python3 scripts/t7/export_csv.py
"""
import csv
import glob
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing_mode as tm   # noqa: E402

OUT = tm.FRAMEWORK / 'analysis' / 't7_0912'
PONTE = tm.T7 / 'runs_ponte_0912_timing'


def build_of(text):
    m = re.search(r'(\d+\.\d+\.\d+\.\d+)', text or '')
    return m.group(1) if m else None


def med(m, key):
    v = m.get(key)
    return None if not v else round(v['median'], 3)


def iqr(m, key):
    v = m.get(key)
    return None if not v or v['iqr_rel'] is None else round(100 * v['iqr_rel'], 2)


def row_of(k, d, serie):
    m = d['metrics']
    method, scene, frame, pt = k.split('/')
    enc = 'encode' if method == 'fcgs' else 'encode_total'
    return dict(
        serie=serie, sequencia=scene, quadro=frame, metodo=method, ponto=pt.replace('lmd', ''),
        n_medidas=m['decode.wall_s']['n'], rodadas=' '.join(map(str, d['protocol']['rounds_used'])),
        build=build_of(d.get('windows_build') or d['hardware'].get('windows')),
        enc_B_med_s=med(m, enc + '.wall_s'), enc_B_iqr_pct=iqr(m, enc + '.wall_s'), enc_A_med_s=med(m, enc + '.cpu_s'),
        dec_B_med_s=med(m, 'decode.wall_s'), dec_B_iqr_pct=iqr(m, 'decode.wall_s'), dec_A_med_s=med(m, 'decode.cpu_s'),
        fcgs_C_med_s=med(m, 'encode.codec_only_s') if method == 'fcgs' else None,
        vpcc_netto_B_med_s=med(m, 'encode_netto.wall_s') if method == 'vpcc' else None,
        n_gaussianos_decodificados=d['n_gaussians_decoded'],
        vram_pico_mib=(max(max(m['encode.vram_peak_mib']['values']), max(m['decode.vram_peak_mib']['values']))
                       if method == 'fcgs' else None),
        valido_tempo=d['flags']['valid_for_time'], dispersao_alta=';'.join(d['flags']['dispersion_high']),
        marca='; '.join(d['flags'].get('marks', [])))


def write(name, rows):
    if not rows:
        sys.exit(f'{name}: nenhuma linha')
    with open(OUT / name, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f'{OUT / name}: {len(rows)} linhas')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tempos = []
    for serie, scenes in (('piloto', 'piloto'), ('ampliada', 'ampliada')):
        for k in tm.discover(scenes):
            p = tm.point_dir(k) / 'timing.json'
            if not p.exists():
                sys.exit(f'falta {p}')
            tempos.append(row_of(k, json.loads(p.read_text()), serie))
    write('t7_tempos.csv', tempos)

    ponte = []
    for k in tm.select('ensaio'):
        old = json.loads((tm.point_dir(k) / 'timing.json').read_text())
        new = json.loads((PONTE / k / 'timing.json').read_text())
        for key in old['metrics']:
            a, b = old['metrics'][key], new['metrics'].get(key)
            if not a or not b or 'vram' in key:
                continue
            ponte.append(dict(metodo=k.split('/')[0], sequencia=k.split('/')[1], ponto=k.split('/')[3].replace('lmd', ''),
                              metrica=key, build_antes=build_of(old['hardware'].get('windows')),
                              med_antes_s=round(a['median'], 3), iqr_antes_pct=round(100 * a['iqr_rel'], 2),
                              build_depois=build_of(new.get('windows_build') or new['hardware'].get('windows')),
                              med_depois_s=round(b['median'], 3), iqr_depois_pct=round(100 * b['iqr_rel'], 2),
                              delta_pct=round(100 * (b['median'] - a['median']) / a['median'], 2),
                              dentro_do_iqr_antes=abs(b['median'] - a['median']) / a['median'] <= a['iqr_rel']))
    write('t7_ponte.csv', ponte)

    novo, amp = [], set(tm.discover('ampliada'))
    for f in sorted(glob.glob(str(tm.RUNS / 'round0*' / '*.json'))):
        if 'superseded' in f:
            continue
        d = json.loads(Path(f).read_text())
        if d['key'] not in amp or d['round'] == 0 or d.get('error'):
            continue
        b = build_of(json.loads(Path(d['session']).read_text())['hardware'].get('windows'))
        if b == '10.0.26300.9974':
            continue
        mm = tm.metrics_of(d['key'], d)
        method, scene, frame, pt = d['key'].split('/')
        enc = 'encode' if method == 'fcgs' else 'encode_total'
        tipo = 'rodada 5' if d['round'] == 5 else f'rodada {d["round"]} medida em 09/12'
        novo.append(dict(sequencia=scene, metodo=method, ponto=pt.replace('lmd', ''), rodada=d['round'], tipo=tipo,
                         build=b, enc_B_s=mm[enc + '.wall_s'], enc_A_s=mm[enc + '.cpu_s'],
                         dec_B_s=mm['decode.wall_s'], dec_A_s=mm['decode.cpu_s'],
                         fcgs_C_s=mm.get('encode.codec_only_s'), vpcc_netto_B_s=mm.get('encode_netto.wall_s')))
    write('t7_build_novo.csv', novo)


if __name__ == '__main__':
    main()
