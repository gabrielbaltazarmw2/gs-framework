#!/usr/bin/env python3
"""T7 p6 - coluna "render + métrica" (D8), reduzida (decisão do central de 07/12, 07:40).

Mede o tempo do job da métrica (Passo D do scripts/evaluate.py) em 16 pontos: as 4 sequências da
piloto x FCGS (lmd1e-4 e lmd16e-4) e V-PCC (r01 e r05). O comando é o que o evaluate.py rodou,
lido da 1a linha de results/<ponto>/eval/metrics.log; só a saída (-o) vai para ~/mpeg/scratch/t7/.
As entradas (fonte do derived_mpeg156 e eval/decoded_pos.ply) são só lidas. Instrumento: timed()
de adapters/vpcc.py (parede por perf_counter, CPU pelo delta de RUSAGE_CHILDREN, pico de RAM).

Critério de aceite por execução: RGB-PSNR idêntico ao do eval/metrics.json e |dYUV| <= 1e-10 dB;
se divergir, o script para (mudança no ambiente; levar ao central).

Subcomandos
  plan       lista os 16 pontos, o comando e as checagens; não roda a métrica
  run        rodadas inteiras, ordem fixa (0 = aquecimento, descartada)
  aggregate  mediana e IQR do tempo de parede; escreve render_metric.json (--to_results: em results/)

Uso
  /usr/bin/python3 scripts/t7/render_metric.py plan
  /usr/bin/python3 scripts/t7/render_metric.py run --rounds 0-3
  /usr/bin/python3 scripts/t7/render_metric.py aggregate --rounds 1-3
"""
import argparse
import datetime as dt
import json
import os
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing_mode as tm   # noqa: E402  (mesmo diretório; só stdlib)

FRAMEWORK = tm.FRAMEWORK
sys.path.insert(0, str(FRAMEWORK / 'adapters'))
sys.path.insert(0, str(FRAMEWORK / 'scripts'))

RM = tm.T7 / 'render_metric'
RUNS, WORK, AGG, SESSIONS = RM / 'runs', RM / 'work', RM / 'agg', RM / 'sessions'
YUV_TOL = 1e-10
DISPERSION = 0.10
EXIT_MISMATCH = 3
LABEL = ('render na CPU + métrica (fonte e decodificado), limite superior; a CTC não define o renderer')


def points():
    keys = tm.discover()
    keep = ('/lmd1e-4', '/lmd16e-4', '/r01', '/r05')
    sel = [k for k in keys if k.endswith(keep)]
    assert len(sel) == 16, sel
    return sel


def stored(key):
    P = tm.point_dir(key)
    mj = json.loads((P / 'eval/metrics.json').read_text())
    first = (P / 'eval/metrics.log').read_text().splitlines()[0]
    cmd = shlex.split(first)
    return P, mj, cmd


def scratch_cmd(cmd, out_txt):
    """Mesmo comando do evaluate.py, só com o -o trocado."""
    c = list(cmd)
    i = c.index('-o')
    c[i + 1] = str(out_txt)
    return c


def arg(cmd, name):
    for i, x in enumerate(cmd):
        if x.startswith(name + '='):
            return x.split('=', 1)[1]
        if x == name and i + 1 < len(cmd):
            return cmd[i + 1]
    return None


def raw_path(rnd, key):
    return RUNS / f'round{rnd:02d}' / (key.replace('/', '__') + '.json')


def checks_static(key):
    P, mj, cmd = stored(key)
    probs = []
    if not Path(cmd[0]).exists():
        probs.append(f'binário ausente {cmd[0]}')
    for flag in ('-a', '-b'):
        f = arg(cmd, flag)
        if not f or not Path(f).exists():
            probs.append(f'{flag} ausente: {f}')
    if arg(cmd, '-b') != str(P / 'eval/decoded_pos.ply'):
        probs.append(f'-b não é o decoded_pos.ply do ponto: {arg(cmd, "-b")}')
    thr = arg(cmd, '--threads')
    if str(mj.get('metric_threads')) != thr:
        probs.append(f'--threads {thr} != metric_threads {mj.get("metric_threads")}')
    if arg(cmd, '--cpu') != '1':
        probs.append('comando sem --cpu=1')
    return P, mj, cmd, probs


# ------------------------------------------------------------------ plan
def cmd_plan(a):
    import evaluate as EV   # noqa: F401  (confere que o parser de métricas importa)
    print(f'framework: {tm.framework_state()}')
    allp, est = [], 0.0
    for k in points():
        P, mj, cmd, probs = checks_static(k)
        allp += [f'{k}: {p}' for p in probs]
        n = tm.vertex_count(P / 'decoded.ply')
        est += mj['metrics_seconds']
        print(f'{k}: N {n} | --threads {arg(cmd, "--threads")} | {arg(cmd, "--width")}x{arg(cmd, "--height")} '
              f'| metrics_seconds guardado {mj["metrics_seconds"]} s | RGB {mj["metrics"]["psnr_rgb_avg"]}')
        if a.show_cmds:
            print('   ', ' '.join(scratch_cmd(cmd, WORK / 'roundNN' / 'ctc_metrics.txt')))
    print(f'\nsoma dos metrics_seconds guardados (com carga, indicativo): {est / 60:.0f} min por rodada '
          f'-> {4 * est / 3600:.1f} h para aquecimento + 3 rodadas')
    print('\nPROBLEMAS:' if allp else '\nsem problemas', *allp, sep='\n  ')
    sys.exit(1 if allp else 0)


# ------------------------------------------------------------------ run
def measure(key, rnd, session):
    import vpcc as V
    import evaluate as EV
    P, mj, cmd, probs = checks_static(key)
    assert not probs, probs
    work = WORK / f'round{rnd:02d}' / key
    work.mkdir(parents=True, exist_ok=True)
    out_txt = work / 'ctc_metrics.txt'
    if out_txt.exists():
        out_txt.unlink()
    c = scratch_cmd(cmd, out_txt)
    rec = dict(schema='t7-render-metric-raw-1', key=key, round=rnd, session=str(session), started=tm.now(),
               framework=tm.framework_state(), context_before=tm.context(),
               env_vars={v: os.environ.get(v) for v in ('OMP_NUM_THREADS', 'OMP_PROC_BIND', 'OMP_PLACES')})
    rc, t = V.timed(c, work, work / 'metrics.log')
    rec['metric'] = t
    rec['finished'] = tm.now()
    err = None
    if rc != 0:
        err = f'métrica exit {rc}; ver {work / "metrics.log"}'
    else:
        new = EV.parse_metrics(out_txt.read_text())
        old = mj['metrics']
        d_yuv = new['psnr_yuv_avg'] - old['psnr_yuv_avg']
        rec['checks'] = dict(psnr_rgb_new=new['psnr_rgb_avg'], psnr_rgb_stored=old['psnr_rgb_avg'],
                             psnr_yuv_new=new['psnr_yuv_avg'], psnr_yuv_stored=old['psnr_yuv_avg'],
                             d_yuv=d_yuv, rgb_equal=new['psnr_rgb_avg'] == old['psnr_rgb_avg'],
                             yuv_within_tol=abs(d_yuv) <= YUV_TOL)
    rec['error'] = err
    out = raw_path(rnd, key)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=2, ensure_ascii=False))
    if err:
        return 1, f'ERRO {key}: {err}'
    ck = rec['checks']
    ok = ck['rgb_equal'] and ck['yuv_within_tol']
    return (0 if ok else EXIT_MISMATCH), (f'    {key}: {t["wall_s"]} s (CPU {t["cpu_user_s"] + t["cpu_sys_s"]:.1f} s) '
                                          f'| RGB igual {ck["rgb_equal"]} | dYUV {d_yuv:.1e}')


def cmd_run(a):
    keys = points()
    fw = tm.framework_state()
    if fw['dirty'] and not a.allow_dirty:
        sys.exit(f'framework com cópia suja ({fw["commit"]}): commit antes (ou --allow_dirty só para teste)')
    SESSIONS.mkdir(parents=True, exist_ok=True)
    session = SESSIONS / f'{dt.datetime.now():%Y%m%d_%H%M%S}.json'
    session.write_text(json.dumps(dict(start=tm.now(), framework=fw, hardware=tm.hardware(), points=keys,
                                       rounds=tm.parse_rounds(a.rounds), argv=sys.argv), indent=2, ensure_ascii=False))
    print(f'sessão {session}', flush=True)
    for rnd in tm.parse_rounds(a.rounds):
        l1, waited = tm.wait_load(a.max_load, a.max_wait_min)
        print(f'== rodada {rnd} ({len(keys)} pontos) | load {l1:.2f} | espera {waited} s | {tm.now()}', flush=True)
        for i, k in enumerate(keys, 1):
            out = raw_path(rnd, k)
            if out.exists() and not a.redo:
                print(f'  [{i}/{len(keys)}] {k}: já medido nesta rodada, pulando', flush=True)
                continue
            if out.exists():
                out.rename(out.with_suffix(f'.superseded_{dt.datetime.now():%Y%m%d_%H%M%S}.json'))
            rc, msg = measure(k, rnd, session)
            print(f'  [{i}/{len(keys)}] {msg}', flush=True)
            if rc == EXIT_MISMATCH:
                sys.exit(f'PARE: métrica diferente da guardada em {k} (rodada {rnd}); mudança no ambiente. '
                         f'Registro em {out}. Levar ao central.')
            if rc != 0:
                sys.exit(f'falha em {k} (rodada {rnd}); nada mais roda')
        print(f'== rodada {rnd} concluída | {tm.now()}', flush=True)


# ------------------------------------------------------------------ aggregate
def cmd_aggregate(a):
    rounds = [r for r in tm.parse_rounds(a.rounds) if r != 0]
    fw = tm.framework_state()
    print(f'{"ponto":50s} {"n":>2s} {"N":>8s} {"PLY MB":>8s} {"thr":>4s} {"B med":>8s} {"IQR%":>5s} {"A med":>8s}  marcas')
    for k in points():
        recs = [json.loads(raw_path(r, k).read_text()) for r in rounds if raw_path(r, k).exists()]
        bad = [x['round'] for x in recs if x.get('error') or not (x['checks']['rgb_equal'] and x['checks']['yuv_within_tol'])]
        if len(recs) < a.min_reps or bad:
            print(f'{k:50s}  --  medidas {len(recs)}, rodadas com problema {bad}')
            continue
        P, mj, cmd = stored(k)
        sess = sorted({x['session'] for x in recs})
        hws = [tm.stable_hw(json.loads(Path(s).read_text())['hardware']) for s in sess]
        wall = tm.stats([x['metric']['wall_s'] for x in recs])
        cpu = tm.stats([round(x['metric']['cpu_user_s'] + x['metric']['cpu_sys_s'], 3) for x in recs])
        rss = max(x['metric']['max_rss_kb'] for x in recs)
        disp = wall['iqr_rel'] is not None and wall['iqr_rel'] > DISPERSION
        out = dict(
            schema='t7-render-metric-1', key=k, created=tm.now(), label=LABEL,
            script=str(Path(__file__).resolve().relative_to(FRAMEWORK)), script_framework=fw,
            raw_framework=sorted({(x['framework']['commit'], x['framework']['dirty']) for x in recs}),
            protocol=dict(decision='central, 07/12 07:40 (D8, opção a reduzida)', warmup='rodada 0, descartada',
                          rounds_used=[x['round'] for x in recs], order='ordem fixa, rodadas alternadas, um job por vez',
                          center='mediana', spread='IQR (quartis inclusivos, interpolação linear)',
                          dispersion_threshold=DISPERSION,
                          instrument='timed() de adapters/vpcc.py: parede por perf_counter, CPU = delta de '
                                     'RUSAGE_CHILDREN, pico de RAM = ru_maxrss',
                          acceptance=f'RGB-PSNR idêntico ao eval/metrics.json e |dYUV| <= {YUV_TOL} dB em toda execução'),
            command=scratch_cmd(cmd, '<scratch>/ctc_metrics.txt'),
            metric_version=next((l.strip() for l in (P / 'eval/metrics.log').read_text().splitlines()
                                 if 'metric version' in l), None),
            metric_threads=int(arg(cmd, '--threads')),
            resolution=f'{arg(cmd, "--width")}x{arg(cmd, "--height")}',
            n_gaussians_decoded=tm.vertex_count(P / 'decoded.ply'),
            decoded_ply_bytes=(P / 'decoded.ply').stat().st_size,
            decoded_pos_ply_bytes=(P / 'eval/decoded_pos.ply').stat().st_size,
            hardware=hws[0], hardware_consistent=all(h == hws[0] for h in hws),
            wall_s=wall, cpu_s=cpu, max_rss_kb=rss,
            flags=dict(dispersion_high=disp))
        if a.to_results:
            dst = P / 'render_metric.json'
            if dst.exists():
                print(f'{k:50s}  --  {dst} já existe; nada sobrescrito')
                continue
        else:
            dst = AGG / k / 'render_metric.json'
            dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(out, indent=2, ensure_ascii=False))
        print(f'{k:50s} {wall["n"]:2d} {out["n_gaussians_decoded"]:8d} {out["decoded_ply_bytes"] / 1e6:8.1f} '
              f'{out["metric_threads"]:4d} {wall["median"]:8.1f} {100 * wall["iqr_rel"]:5.1f} {cpu["median"]:8.1f}  '
              f'{"IQR>10%" if disp else ""}')
    print(f'\nrender_metric.json em {"results/ (pontos novos)" if a.to_results else AGG}')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('plan')
    q.add_argument('--show_cmds', action='store_true')
    q = sp.add_parser('run')
    q.add_argument('--rounds', required=True)
    q.add_argument('--max_load', type=float, default=1.0)
    q.add_argument('--max_wait_min', type=float, default=60)
    q.add_argument('--redo', action='store_true')
    q.add_argument('--allow_dirty', action='store_true')
    q = sp.add_parser('aggregate')
    q.add_argument('--rounds', required=True)
    q.add_argument('--min_reps', type=int, default=3)
    q.add_argument('--to_results', action='store_true')
    a = p.parse_args()
    dict(plan=cmd_plan, run=cmd_run, aggregate=cmd_aggregate)[a.cmd](a)


if __name__ == '__main__':
    main()
