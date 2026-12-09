#!/usr/bin/env python3
"""T7 - modo de tempo (protocolo de tempo de codificação e decodificação).

Reexecuta encode e decode dos pontos da piloto em ~/mpeg/scratch/t7/ com o mesmo instrumento
dos adapters (função timed de adapters/fcgs.py e adapters/vpcc.py: tempo de parede por
perf_counter e CPU pelo delta de RUSAGE_CHILDREN, que inclui os filhos). Em cada execução,
confere bitstream e PLY decodificado contra o ponto guardado em results/ e grava um registro
bruto em scratch. Nada em results/ é alterado: o único arquivo novo lá é o timing.json, escrito
por "aggregate --to_results" e só se ainda não existir.

Subcomandos
  plan       lista os pontos, a configuração lida do manifest e os comandos; não executa codec
  run        roda rodadas inteiras (todos os pontos da lista, ordem fixa), uma depois da outra
  aggregate  mediana e IQR por ponto a partir das rodadas indicadas; escreve timing.json
  point      (interno) mede um ponto; chamado pelo run com o interpretador certo

O orquestrador roda com /usr/bin/python3 (só biblioteca padrão), num shell como o usado para
gerar os pontos. Cada ponto do FCGS roda num processo "conda run -n fcgs" (tmc3 no PATH, torch);
cada ponto do V-PCC roda com /usr/bin/python3, como o adapter. A medida fica dentro desse processo.

Uso
  /usr/bin/python3 scripts/t7/timing_mode.py plan
  /usr/bin/python3 scripts/t7/timing_mode.py run --rounds 0 --points ensaio
  /usr/bin/python3 scripts/t7/timing_mode.py run --rounds 0-5 --points all
  /usr/bin/python3 scripts/t7/timing_mode.py aggregate --rounds 1-5 --points all
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import socket
import statistics
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home()
FRAMEWORK = Path(__file__).resolve().parents[2]
SCRIPT = Path(__file__).resolve()
T7 = HOME / 'mpeg/scratch/t7'
RUNS, WORK, SESSIONS, AGG = T7 / 'runs', T7 / 'work', T7 / 'sessions', T7 / 'timing'
TMC2_DIR = HOME / 'mpeg/methods/tmc2'
IMP_DIR = HOME / 'mpeg/tools/mpeg-gsc-importance_mpeg156'
VPCC_ADAPTER_WORK = HOME / 'mpeg/scratch/vpcc_adapter'

SCENE_SETS = {'piloto': ['manwithfruit_tracked', 'flowerdance', 'breakfast_semitracked', 'bartender_semitracked'],
              'ampliada': ['cinema_semitracked', 'gymnast', 'corsair']}   # amostra ampliada (central, 08/12)
SCENES = SCENE_SETS['piloto']
LAMBDAS = ['1e-4', '2e-4', '4e-4', '8e-4', '16e-4']
RATES = ['r01', 'r02', 'r03', 'r04', 'r05']
FCGS_SERIES = dict(chunk_div=4, mem_sched=2, sync_shapes=1, determ=1)   # critério (6), decisão 5
VPCC_STAGES = ['gstools_camera', 'importance', 'encode', 'decode']
DISPERSION = 0.10   # critério (5): IQR acima de 10% da mediana (parâmetro, não medida)
EXIT_MISMATCH = 3


def results_root():
    p = json.loads((FRAMEWORK / 'configs/paths.json').read_text())['results']
    return Path(os.path.expanduser(p))


RESULTS = results_root()


# ------------------------------------------------------------------ utilidades (só stdlib)
def md5(p, algo='md5'):
    h = hashlib.new(algo)
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def tree_md5(d):
    d = Path(d)
    return {str(p.relative_to(d)): md5(p) for p in sorted(d.rglob('*')) if p.is_file()}


def vertex_count(p):
    """Número de Gaussianos: 'element vertex N' no cabeçalho do PLY (decisão 2)."""
    with open(p, 'rb') as f:
        for _ in range(400):
            line = f.readline().decode('ascii', 'replace').strip()
            if line.startswith('element vertex'):
                return int(line.split()[2])
            if line == 'end_header':
                break
    return None


def sh(cmd, cwd=None, raw=False):
    r = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=cwd, capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout if raw else r.stdout.decode('utf-8', 'replace').strip()


def git_head(d):
    return sh(['git', '-C', str(d), 'rev-parse', 'HEAD'])


def framework_state():
    dirty = sh(['git', '-C', str(FRAMEWORK), 'status', '--porcelain'])
    return dict(commit=git_head(FRAMEWORK), dirty=bool(dirty))


def now():
    return dt.datetime.now().astimezone().isoformat(timespec='seconds')


def context():
    """Estado da máquina logo antes da execução (critério 3: carga e outros usuários)."""
    ps = sh("ps -eo pid,user,pcpu,rss,comm --sort=-pcpu | head -8")
    return dict(time=now(), loadavg=os.getloadavg(), who=sh('who'),
                top_cpu=ps.splitlines() if ps else None)


def key_of(method, scene, frame, pt):
    return f'{method}/{scene}/{frame}/{pt}'


def raw_path(rnd, key):
    return RUNS / f'round{rnd:02d}' / (key.replace('/', '__') + '.json')


def parse_rounds(s):
    out = []
    for part in s.split(','):
        if '-' in part:
            a, b = part.split('-')
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


# ------------------------------------------------------------------ pontos
def scene_list(spec='piloto'):
    if spec in SCENE_SETS:
        return SCENE_SETS[spec]
    return [x.strip() for x in spec.split(',') if x.strip()]


def discover(scenes='piloto'):
    """Pontos em ordem fixa: por sequência, FCGS nos 5 λ e depois V-PCC r01 a r05 (10 por sequência)."""
    keys = []
    sl = scene_list(scenes)
    for s in sl:
        for method, names in (('fcgs', [f'lmd{l}' for l in LAMBDAS]), ('vpcc', RATES)):
            frames = sorted(p.name for p in (RESULTS / method / s).iterdir() if p.is_dir())
            assert len(frames) == 1, f'{method}/{s}: esperado 1 quadro, achei {frames}'
            for n in names:
                p = RESULTS / method / s / frames[0] / n
                assert p.is_dir(), f'ponto ausente: {p}'
                keys.append(key_of(method, s, frames[0], n))
    assert len(keys) == 10 * len(sl), len(keys)
    return keys


def select(spec, scenes='piloto'):
    keys = discover(scenes)
    if spec == 'all':
        return keys
    if spec == 'ensaio':   # critério (2): 1 FCGS e 1 V-PCC, ciclo completo
        return [next(k for k in keys if k.startswith('fcgs/manwithfruit_tracked/') and k.endswith('/lmd1e-4')),
                next(k for k in keys if k.startswith('vpcc/manwithfruit_tracked/') and k.endswith('/r01'))]
    chosen = [k.strip() for k in spec.split(',') if k.strip()]
    bad = [k for k in chosen if k not in keys]
    assert not bad, f'pontos desconhecidos: {bad}'
    return [k for k in keys if k in chosen]   # mantém a ordem fixa


def point_dir(key):
    return RESULTS / key


# ------------------------------------------------------------------ ambiente dos processos
def clean_env():
    """Ambiente sem conda para o V-PCC (o adapter recusa conda ativo): tira CONDA_*, _CE_* e os
    diretórios do conda do PATH."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(('CONDA', '_CE_'))}
    env['PATH'] = ':'.join(p for p in os.environ.get('PATH', '').split(':') if 'conda' not in p)
    return env


def env_report():
    return dict(python=sys.executable, conda_default_env=os.environ.get('CONDA_DEFAULT_ENV'),
                conda_prefix=os.environ.get('CONDA_PREFIX'),
                path_has_conda=any('conda' in p for p in os.environ.get('PATH', '').split(':')),
                tmc3=shutil.which('tmc3'))


def env_problems(method, r):
    if method == 'vpcc':
        bad = [k for k in ('conda_default_env', 'conda_prefix') if r[k]] + (['PATH com conda'] if r['path_has_conda'] else [])
        return [f'V-PCC com conda ativo: {bad}'] if bad else []
    p = []
    if r['conda_default_env'] != 'fcgs':
        p.append(f'FCGS fora do env fcgs: {r["conda_default_env"]}')
    if '/envs/fcgs/' not in (r['python'] or ''):
        p.append(f'python do FCGS não é o do env fcgs: {r["python"]}')
    if not r['tmc3']:
        p.append('tmc3 fora do PATH no env fcgs')
    return p


def worker_cmd(method, args):
    if method == 'fcgs':
        conda = os.environ.get('CONDA_EXE', 'conda')
        return [conda, 'run', '-n', 'fcgs', '--no-capture-output', 'python', SCRIPT] + args, None
    return ['/usr/bin/python3', SCRIPT] + args, clean_env()


def preflight():
    """Checagem do ambiente dentro do script, antes do primeiro job: um processo de cada método."""
    out, probs = {}, []
    for method in ('fcgs', 'vpcc'):
        cmd, env = worker_cmd(method, ['envcheck', '--method', method])
        r = subprocess.run([str(c) for c in cmd], env=env, capture_output=True, text=True)
        try:
            rep = json.loads(r.stdout.strip().splitlines()[-1])
        except (IndexError, ValueError):
            rep = dict(error=(r.stdout + r.stderr)[-500:])
        out[method] = rep
        probs += env_problems(method, rep) if 'error' not in rep else [f'{method}: {rep["error"]}']
    return out, probs


def cmd_envcheck(a):
    print(json.dumps(env_report()))


# ------------------------------------------------------------------ hardware e ambiente
def decode_win(b):
    if b is None:
        return None
    if b.count(b'\x00') > len(b) // 4:
        return b.decode('utf-16-le', 'ignore').replace('\r', '').strip()
    return b.decode('cp850', 'replace').replace('\r', '').strip()


def hardware():
    lscpu = sh('lscpu') or ''
    keep = ('Model name', 'Thread(s) per core', 'Core(s) per socket', 'Socket(s)', 'CPU max MHz', 'CPU(s)')
    mem = dict(l.split(':', 1) for l in Path('/proc/meminfo').read_text().splitlines() if ':' in l)
    smi_q = sh('nvidia-smi -q') or ''
    torch = sh(['conda', 'run', '-n', 'fcgs', 'python', '-c',
                'import json, torch; print(json.dumps([torch.__version__, torch.version.cuda, '
                'torch.backends.cudnn.version()]))'])
    return dict(
        host=socket.gethostname(),
        cpu={k.strip(): v.strip() for k, v in (l.split(':', 1) for l in lscpu.splitlines() if ':' in l)
             if k.strip() in keep},
        nproc_visible=os.cpu_count(),
        mem_total_wsl=mem.get('MemTotal', '').strip(), swap_total_wsl=mem.get('SwapTotal', '').strip(),
        kernel=platform.release(),
        wsl=decode_win(sh('wsl.exe --version', raw=True)),
        windows=decode_win(sh('cmd.exe /c ver', cwd='/mnt/c', raw=True)),
        gpu=sh('nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader'),
        cuda_umd=next((l.split(':', 1)[1].strip() for l in smi_q.splitlines() if 'CUDA UMD Version' in l), None),
        torch_fcgs_env=json.loads(torch.splitlines()[-1]) if torch else None,
        tmc2_commit=git_head(TMC2_DIR), importance_commit=git_head(IMP_DIR),
        notes=['RAM: limite visto pelo WSL2, não necessariamente a RAM física',
               'encoder e decoder do TMC2 sem OpenMP (um núcleo); importância com --threads=2 (comando do adapter)',
               'i9-13900F híbrido (núcleos de desempenho e de eficiência) sob o WSL2: o escalonador decide o núcleo',
               'delta de CPU do FCGS não enxerga o trabalho na GPU',
               '--mem_sched 2 pode deixar o encode do FCGS mais lento que o oficial'])


def stable_hw(h):
    return {k: v for k, v in h.items() if k not in ('notes',)}


# ------------------------------------------------------------------ plan
def cmd_plan(a):
    keys = select(a.points, a.scenes)
    envs, env_probs = preflight()
    print('ambiente:', json.dumps(envs, ensure_ascii=False))
    sys.path.insert(0, str(FRAMEWORK / 'adapters'))
    import vpcc as V   # só stdlib
    print(f'framework: {framework_state()} | results: {RESULTS}')
    print(f'tmc2 HEAD {git_head(TMC2_DIR)} | esperado {V.EXPECTED.get("tmc2")}')
    print(f'importância HEAD {git_head(IMP_DIR)} | EXPECTED do adapter: {V.EXPECTED}')
    tmc3 = sh(['conda', 'run', '-n', 'fcgs', 'which', 'tmc3'])
    print(f'tmc3 no env fcgs: {tmc3}')
    problems, est, md5_cache = list(env_probs), 0.0, {}
    for k in keys:
        P = point_dir(k)
        man = json.loads((P / 'manifest.json').read_text())
        run0 = json.loads((P / 'run.json').read_text())
        n = vertex_count(P / 'decoded.ply')
        if k.startswith('fcgs/'):
            cp = man['codec_params']
            cfg = {x: cp.get(x) for x in FCGS_SERIES}
            if cfg != FCGS_SERIES:
                problems.append(f'{k}: configuração {cfg} != {FCGS_SERIES}')
            src = Path((man.get('encoder_input') or man['input'])['path'])
            want = (man.get('encoder_input') or man['input'])['md5']
            if src not in md5_cache:
                md5_cache[src] = md5(src) if src.exists() else None
            if md5_cache[src] != want:
                problems.append(f'{k}: entrada do encoder {src} md5 {md5_cache[src]} != manifest {want}')
            if 'decoded_fcgs62_sha256' not in run0:
                problems.append(f'{k}: run.json sem decoded_fcgs62_sha256')
            nbits = sum(1 for p in (P / 'bitstream').rglob('*') if p.is_file())
            e = run0['encode']['wall_s'] + run0['decode']['wall_s']
            print(f'{k}: λ {man["rate_param"]["value"]} {cfg} | entrada {src.name} | {nbits} arquivos no bitstream '
                  f'| N {n} | encode+decode guardados {e:.0f} s')
        else:
            st = run0['stages']
            miss = [s for s in VPCC_STAGES if s not in st or 'cmd' not in st[s]]
            if miss:
                problems.append(f'{k}: run.json sem os estágios {miss}')
                continue
            for s in VPCC_STAGES:
                c = sub_paths(st[s]['cmd'])
                exe = Path(c[0]) if c[0].startswith('/') else Path(sub_paths([st[s]['cwd']])[0]) / c[0]
                if not exe.exists():
                    problems.append(f'{k}: executável ausente {exe}')
            for f in ('bitstream_md5', 'decoded_raw_md5'):
                if f not in run0:
                    problems.append(f'{k}: run.json sem {f}')
            e = sum(st[s]['wall_s'] for s in VPCC_STAGES)
            print(f'{k}: N {n} | estágios {VPCC_STAGES} | soma guardada {e:.0f} s')
            if a.show_cmds:
                for s in VPCC_STAGES:
                    print('   ', s, ' '.join(sub_paths(st[s]['cmd'])))
        est += e
    print(f'\n{len(keys)} pontos: ' + ', '.join(f'{s} {sum(1 for k in keys if k.split("/")[1] == s and k.startswith(m))}{m}'
                                       for s in scene_list(a.scenes) for m in ('fcgs', 'vpcc')))
    print(f'\nsoma dos tempos guardados (com carga, só indicativo): {est / 60:.0f} min por rodada'
          f' -> {6 * est / 3600:.1f} h para aquecimento + 5 rodadas, sem a espera de carga nem o overhead do conda run')
    print('\nhardware:', json.dumps(hardware(), indent=1, ensure_ascii=False))
    print('\nPROBLEMAS:' if problems else '\nsem problemas', *problems, sep='\n  ')
    sys.exit(1 if problems else 0)


def sub_paths(cmd):
    old, new = str(VPCC_ADAPTER_WORK), str(WORK / 'vpcc')
    return [str(c).replace(old, new) for c in cmd]


# ------------------------------------------------------------------ run (orquestrador)
def wait_load(max_load, max_wait_min):
    t0 = time.time()
    while True:
        l1 = os.getloadavg()[0]
        if l1 < max_load:
            return l1, round(time.time() - t0)
        if time.time() - t0 > max_wait_min * 60:
            sys.exit(f'load {l1:.2f} >= {max_load} por mais de {max_wait_min} min: rodada não iniciada (critério 3)')
        print(f'  load {l1:.2f} >= {max_load}; esperando 30 s')
        time.sleep(30)


def cmd_run(a):
    keys = select(a.points, a.scenes)
    fw = framework_state()
    if fw['dirty'] and not a.allow_dirty:
        sys.exit(f'framework com cópia suja ({fw["commit"]}): commit antes (ou --allow_dirty só para teste)')
    envs, env_probs = preflight()
    print('ambiente:', json.dumps(envs, ensure_ascii=False), flush=True)
    if env_probs:
        sys.exit('ambiente fora do esperado, nada roda: ' + '; '.join(env_probs))
    SESSIONS.mkdir(parents=True, exist_ok=True)
    session = SESSIONS / f'{dt.datetime.now():%Y%m%d_%H%M%S}.json'
    session.write_text(json.dumps(dict(start=now(), framework=fw, hardware=hardware(), points=keys, env_preflight=envs,
                                       rounds=parse_rounds(a.rounds), argv=sys.argv), indent=2, ensure_ascii=False))
    print(f'sessão {session}', flush=True)
    for rnd in parse_rounds(a.rounds):
        l1, waited = wait_load(a.max_load, a.max_wait_min)
        print(f'== rodada {rnd} ({len(keys)} pontos) | load {l1:.2f} | espera {waited} s | {now()}', flush=True)
        for i, k in enumerate(keys, 1):
            out = raw_path(rnd, k)
            if out.exists():
                if not a.redo:
                    print(f'  [{i}/{len(keys)}] {k}: já medido nesta rodada, pulando', flush=True)
                    continue
                out.rename(out.with_suffix(f'.superseded_{dt.datetime.now():%Y%m%d_%H%M%S}.json'))
            cmd, env = worker_cmd(k.split('/')[0], ['point', '--key', k, '--round', str(rnd), '--session', str(session),
                                                    '--runs_dir', str(RUNS)])
            t0 = time.time()
            rc = subprocess.run([str(c) for c in cmd], env=env).returncode
            print(f'  [{i}/{len(keys)}] {k}: exit {rc} ({time.time() - t0:.0f} s com o overhead)', flush=True)
            if rc == EXIT_MISMATCH:
                sys.exit(f'PARE: bitstream ou PLY decodificado diferente do guardado em {k} (rodada {rnd}). '
                         f'Registro em {out}. Levar ao central (critério 1).')
            if rc != 0:
                sys.exit(f'falha em {k} (rodada {rnd}, exit {rc}); nada mais roda')
        print(f'== rodada {rnd} concluída | {now()}', flush=True)


# ------------------------------------------------------------------ point (mede um ponto)
def check_series_fcgs(man):
    cfg = {x: man['codec_params'].get(x) for x in FCGS_SERIES}
    assert cfg == FCGS_SERIES, f'configuração {cfg} != série {FCGS_SERIES}'
    return cfg


def point_fcgs(k, P, man, run0, rec):
    sys.path.insert(0, str(FRAMEWORK / 'adapters'))
    import fcgs as F
    assert F.LAMBDAS == LAMBDAS
    assert shutil.which('tmc3'), 'tmc3 não está no PATH (env fcgs)'
    lmd = man['rate_param']['value']
    assert P.name == f'lmd{lmd}', (P.name, lmd)
    cfg = check_series_fcgs(man)
    src = Path((man.get('encoder_input') or man['input'])['path'])
    work = WORK / k
    shutil.rmtree(work, ignore_errors=True)
    (work / 'bits').mkdir(parents=True)
    rec['gpu_before'] = F.gpu_state()   # base de VRAM só registrada (decisão do transbordo); sem abortar
    rec['context_before'] = context()
    enc_cmd = [sys.executable, 'encode_single_scene.py', '--lmd', lmd, '--chunk_div', str(cfg['chunk_div']),
               '--ply_path_from', str(src), '--bit_path_to', str(work / 'bits'), '--determ', str(cfg['determ']),
               '--mem_sched', str(cfg['mem_sched']), '--sync_shapes', str(cfg['sync_shapes'])]   # = adapters/fcgs.py
    rc, te = F.timed(enc_cmd, F.FCGS_DIR, work / 'encode.log')
    te['cmd'] = [str(c) for c in enc_cmd]
    if rc != 0:
        rec['encode'] = te
        return f'encode exit {rc}; ver {work / "encode.log"}'
    m = re.search(r'^time:\s*([0-9.eE+-]+)', (work / 'encode.log').read_text(), re.M)
    te['codec_only_s'] = float(m.group(1)) if m else None   # (C): compress() entre dois cuda.synchronize
    F.write_header(work / 'bits', lmd, cfg['chunk_div'])
    raw = work / 'decoded_fcgs62.ply'
    rc, td = F.decode_bitstream(work / 'bits', raw, work / 'decode.log')
    rec['encode'], rec['decode'] = te, td
    if rc != 0:
        return f'decode exit {rc}; ver {work / "decode.log"}'
    new_bits, old_bits = tree_md5(work / 'bits'), tree_md5(P / 'bitstream')
    dec_sha = md5(raw, 'sha256')
    rec['checks'] = dict(
        bitstream_files=len(new_bits), bitstream_equal=new_bits == old_bits,
        bitstream_diff=sorted(set(new_bits.items()) ^ set(old_bits.items()))[:10],
        decoded_sha256=dec_sha, decoded_md5=md5(raw), decoded_equal=dec_sha == run0['decoded_fcgs62_sha256'],
        n_gaussians_decoded=vertex_count(raw), n_gaussians_stored=vertex_count(P / 'decoded.ply'),
        vram_near_limit=bool(te.get('vram_near_limit') or td.get('vram_near_limit')))
    rec['config'] = dict(lmd=lmd, encoder_input=str(src), **cfg)
    return None


def point_vpcc(k, P, man, run0, rec):
    sys.path.insert(0, str(FRAMEWORK / 'adapters'))
    import vpcc as V
    assert git_head(TMC2_DIR) == V.EXPECTED['tmc2'], 'TMC2 fora da versão travada'
    st = run0['stages']
    frame_work = WORK / 'vpcc' / k.split('/')[1] / k.split('/')[2]
    shutil.rmtree(frame_work, ignore_errors=True)   # importância recalculada em toda execução (sem cache)
    logs = T7 / 'logs' / f'round{rec["round"]:02d}' / k
    logs.mkdir(parents=True, exist_ok=True)
    cmds = {s: sub_paths(st[s]['cmd']) for s in VPCC_STAGES}
    cwds = {s: sub_paths([st[s]['cwd']])[0] for s in VPCC_STAGES}
    new = str(WORK / 'vpcc')
    for s in VPCC_STAGES:
        Path(cwds[s]).mkdir(parents=True, exist_ok=True)
        for c in cmds[s]:
            v = c.split('=', 1)[-1]
            if v.startswith(new):
                Path(v).parent.mkdir(parents=True, exist_ok=True)
    rec['context_before'] = context()
    rec['stages'] = {}
    for s in VPCC_STAGES:
        rc, t = V.timed(cmds[s], cwds[s], logs / f'{s}.log')
        rec['stages'][s] = t
        if rc != 0:
            return f'{s} exit {rc}; ver {logs / (s + ".log")}'
    binp = Path(next(c.split('=', 1)[1] for c in cmds['encode'] if c.startswith('--compressedStreamPath=')))
    pat = next(c.split('=', 1)[1] for c in cmds['decode'] if c.startswith('--reconstructedDataPath='))
    dec = sorted(Path(pat).parent.glob(Path(pat).name.replace('%04i', '*')))
    assert len(dec) == 1, f'PLY decodificado: {dec}'
    stored_bins = sorted((P / 'bitstream').glob('*.bin'))
    bmd5 = md5(binp)
    rec['checks'] = dict(
        bitstream_md5=bmd5, bitstream_equal=bmd5 == run0['bitstream_md5'],
        bitstream_equal_file=len(stored_bins) == 1 and md5(stored_bins[0]) == bmd5,
        decoded_md5=md5(dec[0]), decoded_equal=md5(dec[0]) == run0['decoded_raw_md5'],
        n_gaussians_decoded=vertex_count(dec[0]), n_gaussians_stored=vertex_count(P / 'decoded.ply'))
    rec['config'] = dict(tmc2=git_head(TMC2_DIR), importance=git_head(IMP_DIR),
                         rate=P.name, importance_recomputed=True)
    return None


def cmd_point(a):
    k = a.key
    P = point_dir(k)
    man = json.loads((P / 'manifest.json').read_text())
    run0 = json.loads((P / 'run.json').read_text())
    rec = dict(schema='t7-raw-1', key=k, round=a.round, session=a.session, started=now(),
               framework=framework_state(), interpreter=sys.executable,
               env_vars={v: os.environ.get(v) for v in ('OMP_NUM_THREADS', 'PYTORCH_CUDA_ALLOC_CONF',
                                                        'CUDA_VISIBLE_DEVICES', 'CONDA_DEFAULT_ENV')})
    rec['env'] = env_report()
    ep = env_problems(k.split('/')[0], rec['env'])
    err = '; '.join(ep) if ep else (point_fcgs if k.startswith('fcgs/') else point_vpcc)(k, P, man, run0, rec)
    rec['finished'] = now()
    rec['error'] = err
    out = raw_path(a.round, k)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=2, ensure_ascii=False))
    if err:
        print(f'    ERRO {k}: {err}')
        sys.exit(1)
    c = rec['checks']
    ok = c['bitstream_equal'] and c['decoded_equal'] and c['n_gaussians_decoded'] == c['n_gaussians_stored']
    if k.startswith('fcgs/'):
        print(f'    encode {rec["encode"]["wall_s"]} s (codec {rec["encode"]["codec_only_s"]}) | decode '
              f'{rec["decode"]["wall_s"]} s | VRAM {rec["encode"]["vram_peak_mib"]}/{rec["decode"]["vram_peak_mib"]} MiB'
              f' | bits {c["bitstream_equal"]} | ply {c["decoded_equal"]} | N {c["n_gaussians_decoded"]}')
    else:
        print('    ' + ' | '.join(f'{s} {rec["stages"][s]["wall_s"]} s' for s in VPCC_STAGES)
              + f' | bits {c["bitstream_equal"]} | ply {c["decoded_equal"]} | N {c["n_gaussians_decoded"]}')
    sys.exit(0 if ok else EXIT_MISMATCH)


# ------------------------------------------------------------------ aggregate
def stats(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    med = statistics.median(vals)
    if len(vals) >= 2:
        q1, _, q3 = statistics.quantiles(vals, n=4, method='inclusive')   # = numpy.percentile linear
    else:
        q1 = q3 = vals[0]
    iqr = q3 - q1
    return dict(n=len(vals), values=vals, median=med, q1=q1, q3=q3, iqr=iqr,
                iqr_rel=(iqr / med) if med else None)


def metrics_of(k, r):
    cpu = lambda t: round(t['cpu_user_s'] + t['cpu_sys_s'], 3)
    if k.startswith('fcgs/'):
        return {'encode.wall_s': r['encode']['wall_s'], 'encode.cpu_s': cpu(r['encode']),
                'encode.codec_only_s': r['encode'].get('codec_only_s'),
                'decode.wall_s': r['decode']['wall_s'], 'decode.cpu_s': cpu(r['decode']),
                'encode.vram_peak_mib': r['encode'].get('vram_peak_mib'),
                'decode.vram_peak_mib': r['decode'].get('vram_peak_mib')}
    s = r['stages']
    m = {}
    for x in VPCC_STAGES:
        m[f'stage.{x}.wall_s'], m[f'stage.{x}.cpu_s'] = s[x]['wall_s'], cpu(s[x])
    pre = ['gstools_camera', 'importance', 'encode']
    m['encode_netto.wall_s'], m['encode_netto.cpu_s'] = s['encode']['wall_s'], cpu(s['encode'])
    m['encode_total.wall_s'] = round(sum(s[x]['wall_s'] for x in pre), 3)
    m['encode_total.cpu_s'] = round(sum(cpu(s[x]) for x in pre), 3)
    m['decode.wall_s'], m['decode.cpu_s'] = s['decode']['wall_s'], cpu(s['decode'])
    return m


def dispersion_keys(k):
    if k.startswith('fcgs/'):
        return ['encode.wall_s', 'encode.cpu_s', 'decode.wall_s', 'decode.cpu_s']
    return ['encode_netto.wall_s', 'encode_netto.cpu_s', 'encode_total.wall_s', 'encode_total.cpu_s',
            'decode.wall_s', 'decode.cpu_s']


def cmd_aggregate(a):
    keys = select(a.points, a.scenes)
    rounds = [r for r in parse_rounds(a.rounds) if r != 0]   # rodada 0 = aquecimento, descartada
    fw = framework_state()
    plan = json.loads(Path(a.plan).expanduser().read_text()) if getattr(a, 'plan', None) else {}
    summary = []
    for k in keys:
        recs = []
        pk = plan.get(k, {})
        for r in pk.get('rounds', rounds):
            p = raw_path(r, k)
            if p.exists():
                recs.append(json.loads(p.read_text()))
        problems = []
        if len(recs) < a.min_reps:
            problems.append(f'só {len(recs)} medidas (mínimo {a.min_reps})')
        bad = [x['round'] for x in recs if x.get('error') or not x['checks']['bitstream_equal']
               or not x['checks']['decoded_equal']]
        if bad:
            problems.append(f'rodadas com erro ou saída diferente: {bad}')
        builds = sorted({json.loads(Path(x['session']).read_text())['hardware'].get('windows') for x in recs})
        if len(builds) > 1:
            problems.append(f'medidas de builds diferentes do Windows: {builds}')
        if problems:
            summary.append((k, None, problems))
            continue
        sess = {x['session'] for x in recs}
        hws = [stable_hw(json.loads(Path(s).read_text())['hardware']) for s in sorted(sess)]
        per = [metrics_of(k, x) for x in recs]
        mets = {m: stats([p[m] for p in per]) for m in per[0]}
        disp = [m for m in dispersion_keys(k) if mets[m] and mets[m]['iqr_rel'] is not None
                and mets[m]['iqr_rel'] > DISPERSION]
        vram_bad = [x['round'] for x in recs if x['checks'].get('vram_near_limit')]
        out = dict(
            schema='t7-timing-1', key=k, created=now(), script=str(SCRIPT.relative_to(FRAMEWORK)),
            script_framework=fw, raw_framework=sorted({(x['framework']['commit'], x['framework']['dirty'])
                                                       for x in recs}),
            protocol=dict(warmup='rodada 0, descartada', rounds_used=[x['round'] for x in recs],
                          order='ordem fixa: por sequência, FCGS nos 5 λ e depois V-PCC r01 a r05; rodadas alternadas',
                          one_job_at_a_time=True, center='mediana', spread='IQR (quartis inclusivos, interpolação linear)',
                          dispersion_threshold=DISPERSION, instrument='timed() do adapter: parede por perf_counter, '
                          'CPU = delta de RUSAGE_CHILDREN (user + sys, inclui filhos)'),
            hardware=hws[0], hardware_consistent=all(h == hws[0] for h in hws),
            windows_build=builds[0], plan_note=pk.get('note'),
            notes=json.loads(Path(sorted(sess)[0]).read_text())['hardware']['notes'],
            config=recs[0]['config'],
            n_gaussians_decoded=recs[0]['checks']['n_gaussians_decoded'],
            checks=dict(bitstream_equal_all=True, decoded_equal_all=True),
            metrics=mets,
            flags=dict(dispersion_high=disp, vram_invalid_rounds=vram_bad, valid_for_time=not vram_bad,
                       marks=pk.get('marks', [])))
        if a.to_results and getattr(a, 'runs_dir', None):
            sys.exit('--to_results não vale com --runs_dir (ponte e medidas à parte ficam em scratch)')
        if a.to_results:
            dst = point_dir(k) / 'timing.json'
            if dst.exists():
                problems.append(f'{dst} já existe; nada sobrescrito')
                summary.append((k, None, problems))
                continue
        else:
            dst = (AGG if not getattr(a, 'runs_dir', None) else RUNS.parent / (RUNS.name + '_timing')) / k / 'timing.json'
            dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(out, indent=2, ensure_ascii=False))
        summary.append((k, out, []))
    print(f'{"ponto":58s} {"n":>2s} {"enc B med":>10s} {"IQR%":>5s} {"dec B med":>10s} {"IQR%":>5s}  marcas')
    for k, out, probs in summary:
        if out is None:
            print(f'{k:58s}  --  {"; ".join(probs)}')
            continue
        e = out['metrics']['encode.wall_s' if k.startswith('fcgs/') else 'encode_total.wall_s']
        d = out['metrics']['decode.wall_s']
        marks = []
        if out['flags']['marks']:
            marks += out['flags']['marks']
        if out['flags']['dispersion_high']:
            marks.append('IQR>10%: ' + ','.join(out['flags']['dispersion_high']))
        if not out['flags']['valid_for_time']:
            marks.append(f'VRAM>95% nas rodadas {out["flags"]["vram_invalid_rounds"]}')
        print(f'{k:58s} {e["n"]:2d} {e["median"]:10.2f} {100 * e["iqr_rel"]:5.1f} {d["median"]:10.2f} '
              f'{100 * d["iqr_rel"]:5.1f}  {"; ".join(marks)}')
    print(f'\ntiming.json em {"results/ (pontos novos)" if a.to_results else AGG}')


# ------------------------------------------------------------------ main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('plan')
    q.add_argument('--points', default='all', help="'all', 'ensaio' ou chaves separadas por vírgula")
    q.add_argument('--scenes', default='piloto', help="'piloto', 'ampliada' ou sequências separadas por vírgula")
    q.add_argument('--show_cmds', action='store_true')
    q = sp.add_parser('run')
    q.add_argument('--rounds', required=True, help="ex.: 0, 0-5, 6")
    q.add_argument('--points', default='all')
    q.add_argument('--scenes', default='piloto')
    q.add_argument('--runs_dir', help='pasta dos registros brutos (padrão: scratch/t7/runs); ex.: a ponte em pasta própria')
    q.add_argument('--max_load', type=float, default=1.0)
    q.add_argument('--max_wait_min', type=float, default=20)
    q.add_argument('--redo', action='store_true', help='remede ponto já medido na rodada (o antigo fica como .superseded)')
    q.add_argument('--allow_dirty', action='store_true')
    q = sp.add_parser('point')
    q.add_argument('--runs_dir')
    q.add_argument('--key', required=True)
    q.add_argument('--round', type=int, required=True)
    q.add_argument('--session', required=True)
    q = sp.add_parser('envcheck')
    q.add_argument('--method', choices=['fcgs', 'vpcc'], required=True)
    q = sp.add_parser('aggregate')
    q.add_argument('--rounds', required=True)
    q.add_argument('--points', default='all')
    q.add_argument('--scenes', default='piloto')
    q.add_argument('--runs_dir')
    q.add_argument('--plan', help='JSON {ponto: {rounds: [...], marks: [...], note: ...}}: rodadas e marcas por ponto')
    q.add_argument('--min_reps', type=int, default=5)
    q.add_argument('--to_results', action='store_true', help='escreve results/<ponto>/timing.json se não existir')
    a = p.parse_args()
    global RUNS
    if getattr(a, 'runs_dir', None):
        RUNS = Path(a.runs_dir).expanduser().resolve()
    dict(plan=cmd_plan, run=cmd_run, point=cmd_point, aggregate=cmd_aggregate, envcheck=cmd_envcheck)[a.cmd](a)


if __name__ == '__main__':
    main()
