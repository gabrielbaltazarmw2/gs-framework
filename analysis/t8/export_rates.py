#!/usr/bin/env python3
"""T8 p5 (08/12): taxas por ponto do FCGS para a análise da reunião de 11/12. Só leitura de results/ e scratch/.
fcgs_rates_7seq.csv: sequência, λ, R_total (rate_bytes do run.json = soma do bitstream, com cabeçalho; conferido)
  e R_pos (soma dos xyz_gpcc.bin do ponto, a geometria codificada pelo G-PCC).
manwithfruit_bytes_3curvas.csv: os 15 pontos da manwithfruit nas três configurações da figura RD."""
import csv, json
from pathlib import Path
H = Path.home()/'mpeg'; OUT = Path(__file__).resolve().parent
LAM = ['1e-4', '2e-4', '4e-4', '8e-4', '16e-4']
SEQ = ['breakfast_semitracked', 'bartender_semitracked', 'cinema_semitracked',
       'manwithfruit_tracked', 'flowerdance', 'gymnast', 'corsair']
def frame(s): return json.load(open(H/'framework/configs/scenes.json'))[s]['frame']
def point(root, s, l):
    p = root/s/frame(s)/f'lmd{l}'; run = json.load(open(p/'run.json')); bs = p/'bitstream'
    tot = sum(f.stat().st_size for f in bs.rglob('*') if f.is_file())
    assert tot == run['rate_bytes'], f'{p}: soma {tot} != rate_bytes {run["rate_bytes"]}'
    pos = sum(f.stat().st_size for f in bs.rglob('xyz_gpcc.bin'))
    e = p/'eval/metrics.json'; rgb = json.load(open(e))['metrics']['psnr_rgb_avg'] if e.exists() else ''
    cp = json.load(open(p/'manifest.json')).get('codec_params', {})
    return p, run['rate_bytes'], pos, rgb, cp
with open(OUT/'fcgs_rates_7seq.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['sequencia', 'classe', 'lambda', 'R_total_bytes', 'R_pos_bytes', 'R_pos_frac', 'rgb_psnr'])
    cl = json.load(open(H/'framework/configs/scenes.json'))
    for s in SEQ:
        for l in LAM:
            p, rt, rp, rgb, _ = point(H/'results/fcgs', s, l)
            w.writerow([s, cl[s]['classe'], l, rt, rp, f'{rp/rt:.4f}', rgb if rgb == '' else f'{rgb:.4f}'])
CURVAS = [('oficial_div2_ms0_sem_T17_T18', H/'scratch/t8_div2_pontos/fcgs'),
          ('antes_T18_div4_ms2_sync0', H/'scratch/t8_oc_pre_t18'),
          ('depois_T18_div4_ms2_sync1', H/'results/fcgs')]
with open(OUT/'manwithfruit_bytes_3curvas.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['curva', 'lambda', 'chunk_div', 'mem_sched', 'sync_shapes', 'R_total_bytes', 'R_pos_bytes', 'rgb_psnr', 'origem'])
    for nome, root in CURVAS:
        for l in LAM:
            p, rt, rp, rgb, cp = point(root, 'manwithfruit_tracked', l)
            w.writerow([nome, l, cp.get('chunk_div', ''), cp.get('mem_sched', 0), cp.get('sync_shapes', 0), rt, rp,
                        rgb if rgb == '' else f'{rgb:.4f}', str(p.relative_to(H))])
print('ok: 35 + 15 pontos; R_total conferido contra a soma do bitstream em todos')
