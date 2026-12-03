#!/usr/bin/env python3
"""Adapter do V-PCC (TMC2) para o contrato de saída do framework (T9).

Cadeia do ctc/README.md do TMC2 release-28.0 (a mesma de scripts/t9/run_vpcc_repro.sh,
que reproduziu o anchor byte a byte em 01/12): gstools camera -> importância ->
PccGs4AppEncoder (gs-ctc-anchor.cfg + hm-main10/rate/<rNN>.cfg, sem overrides) -> PccAppDecoder.
A métrica não roda aqui: o ponto é avaliado depois pelo scripts/evaluate.py, como os outros métodos.

Grava o ponto em <results>/vpcc/<cena>/<frame>/<rNN>/ com:
  bitstream/      só o .bin. O decoder não precisa de mais nada: o --startFrameNumber só numera
                  o arquivo de saída (decodificar com 0 dá o mesmo PLY, teste de 01/12), então a
                  taxa é o tamanho do .bin pela regra única (5/11).
  logs/           encode.log, decode.log e as estatísticas em texto que o TMC2 escreve ao lado do .bin
                  (_enc_bitstream.txt, _dec_bitstream.txt); o decoder não as lê, então não entram na taxa
  decoded.ply     59 propriedades float32 na ordem canônica (convertido do PLY do decoder)
  manifest.json   contrato + codec_params + env + input (versões, cfg, compilador)
  run.json        registro bruto da execução por estágio (parede, CPU com filhos, pico de RAM),
                  md5 do PLY do decoder antes da conversão; não é resultado da T7 (timing.json)

Só biblioteca padrão (roda com /usr/bin/python3, fora do conda).
Uso:  /usr/bin/python3 adapters/vpcc.py --scene manwithfruit_tracked --rate all
      /usr/bin/python3 adapters/vpcc.py --scene flowerdance --rate r01
"""
import argparse, glob, hashlib, json, os, platform, resource, shutil, struct, subprocess, sys, time
from pathlib import Path

HOME = Path.home()
FRAMEWORK = Path(__file__).resolve().parent.parent
TMC2 = HOME / 'mpeg/methods/tmc2'
IMP_DIR = HOME / 'mpeg/tools/mpeg-gsc-importance_mpeg156'
IMP_BIN = IMP_DIR / 'build/gcc/Release/bin/importance-scores'
GST_DIR = HOME / 'mpeg/tools/mpeg-gsc-tools_mpeg156'
GST_BIN = GST_DIR / 'gsTools/build/msvc/Release/bin/gstools'
MET_DIR = HOME / 'mpeg/tools/mpeg-gsc-metrics_mpeg156'
ENC = 'bin/PccGs4AppEncoder'
DEC = 'bin/PccAppDecoder'
ANCHOR_CFG = 'cfg/gs4/gs-ctc-anchor.cfg'
RATE_CFG = 'cfg/gs4/hm-main10/rate/{}.cfg'
RATES = ['r01', 'r02', 'r03', 'r04', 'r05']

# versões travadas (D1, D2): o adapter recusa rodar se o que está no disco for outra coisa
EXPECTED = dict(tmc2='f891c019fea86e46bed367532248eb25e2c49503',
                importance='47c7fa8af3f3e546f7feb0944262b78885523af1',
                metrics='c58059e8', gstools='fc83aae3')

CANON = (['x', 'y', 'z', 'f_dc_0', 'f_dc_1', 'f_dc_2'] + [f'f_rest_{i}' for i in range(45)]
         + ['opacity', 'scale_0', 'scale_1', 'scale_2', 'rot_0', 'rot_1', 'rot_2', 'rot_3'])
assert len(CANON) == 59


# ---------------------------------------------------------------- utilidades
def file_hash(p, algo='sha256'):
    h = hashlib.new(algo)
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def out(cmd, cwd=None):
    r = subprocess.run(cmd, shell=True, cwd=cwd, text=True, capture_output=True)
    return r.stdout.strip() if r.returncode == 0 else None


def timed(cmd, cwd, log_path):
    """Instrumento da T7 (decisão de 28/10): delta de CPU incluindo processos filhos e tempo
    de parede, só em volta da chamada. O pico de RAM vem do rusage do próprio job (wait4)."""
    cmd = [str(c) for c in cmd]
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.perf_counter()
    with open(log_path, 'w') as f:
        f.write(' '.join(cmd) + '\n\n'); f.flush()
        p = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
        _, status, ru = os.wait4(p.pid, 0)
    t1 = time.perf_counter()
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    p.returncode = os.waitstatus_to_exitcode(status)
    return p.returncode, dict(cmd=cmd, cwd=str(cwd), wall_s=round(t1 - t0, 3),
                              cpu_user_s=round(r1.ru_utime - r0.ru_utime, 3),
                              cpu_sys_s=round(r1.ru_stime - r0.ru_stime, 3),
                              max_rss_kb=ru.ru_maxrss, exit=p.returncode)


def find_md5(ply):
    """md5 oficial nos .md5 da pasta da sequência ('<hash> [*]plys/<frame>.ply' ou '<hash> <frame>.ply')."""
    rel = f'{ply.parent.name}/{ply.name}'
    for m in sorted(glob.glob(str(ply.parent.parent / '*.md5'))):
        for line in open(m):
            parts = line.split()
            if len(parts) == 2 and parts[1].lstrip('*') in (rel, ply.name):
                return parts[0]
    return None


# --------------------------------------------------- PLY -> canônico (59 float32)
PLY_TYPES = {'char': 'b', 'int8': 'b', 'uchar': 'B', 'uint8': 'B', 'short': 'h', 'int16': 'h',
             'ushort': 'H', 'uint16': 'H', 'int': 'i', 'int32': 'i', 'uint': 'I', 'uint32': 'I',
             'float': 'f', 'float32': 'f', 'double': 'd', 'float64': 'd'}


def read_ply_header(path):
    with open(path, 'rb') as f:
        lines = []
        while True:
            line = f.readline()
            if not line:
                raise ValueError(f'{path}: cabeçalho PLY sem end_header')
            lines.append(line.decode('ascii').strip())
            if lines[-1] == 'end_header':
                break
        offset = f.tell()
    fmt, n, props, elem = None, None, [], None
    for l in lines:
        t = l.split()
        if not t:
            continue
        if t[0] == 'format':
            fmt = t[1]
        elif t[0] == 'element':
            elem = t[1]
            if elem == 'vertex':
                n = int(t[2])
            elif int(t[2]) > 0:
                raise ValueError(f'{path}: elemento extra não suportado: {l}')
        elif t[0] == 'property' and elem == 'vertex':
            if t[1] == 'list':
                raise ValueError(f'{path}: property list não suportada')
            props.append((t[2], t[1]))
    return dict(format=fmt, n=n, props=props, offset=offset, header=lines)


def to_canonical(src, dst):
    """Escreve dst com as 59 propriedades canônicas em float32, na ordem do contrato.
    Se src já está assim (mesmos nomes, mesma ordem, todos float), copia os bytes."""
    h = read_ply_header(src)
    if h['format'] != 'binary_little_endian':
        raise ValueError(f'{src}: formato {h["format"]} não suportado')
    names = [p for p, _ in h['props']]
    missing = [c for c in CANON if c not in names]
    if missing:
        raise ValueError(f'{src}: propriedades ausentes: {missing}')
    types = [PLY_TYPES[t] for _, t in h['props']]
    info = dict(n=h['n'], src_props=[f'{t} {p}' for p, t in h['props']],
                dropped=[p for p in names if p not in CANON])
    if names == CANON and all(t == 'f' for t in types):
        shutil.copyfile(src, dst)
        info['conversion'] = 'nenhuma (já canônico, cópia byte a byte)'
        return info
    row = struct.Struct('<' + ''.join(types))
    idx = [names.index(c) for c in CANON]
    conv = [types[i] != 'f' for i in idx]
    out_row = struct.Struct('<' + 'f' * 59)
    header = ('ply\nformat binary_little_endian 1.0\n'
              f'element vertex {h["n"]}\n' + ''.join(f'property float {c}\n' for c in CANON) + 'end_header\n')
    with open(src, 'rb') as f, open(dst, 'wb') as g:
        f.seek(h['offset'])
        data = f.read(row.size * h['n'])
        if len(data) != row.size * h['n']:
            raise ValueError(f'{src}: dados truncados')
        g.write(header.encode('ascii'))
        buf = bytearray()
        for vals in row.iter_unpack(data):
            buf += out_row.pack(*(vals[i] for i in idx))
            if len(buf) > (8 << 20):
                g.write(buf); buf.clear()
        g.write(buf)
    info['conversion'] = ('reordenado para o canônico' + (', com tipos convertidos para float32' if any(conv) else '')
                          + (f'; descartadas: {info["dropped"]}' if info['dropped'] else ''))
    return info


# ------------------------------------------------------------------ ambiente
def framework_state():
    """Commit e cópia suja do framework (regra de Git de 5/11): arquivo versionado modificado,
    ou o próprio adapter fora do git ou modificado."""
    commit = out('git rev-parse --short HEAD', cwd=FRAMEWORK)
    tracked = out('git status --porcelain --untracked-files=no', cwd=FRAMEWORK) or ''
    me = os.path.relpath(Path(__file__).resolve(), FRAMEWORK)
    mine = out(f'git status --porcelain -- "{me}"', cwd=FRAMEWORK) or ''
    dirty = sorted({l[3:] for l in (tracked + '\n' + mine).splitlines() if l.strip()})
    return commit, bool(dirty), dirty


def cmake_cache(key):
    c = TMC2 / 'build/Release/CMakeCache.txt'
    if not c.exists():
        return None
    for line in open(c):
        if line.startswith(key + ':'):
            return line.split('=', 1)[1].strip()
    return None


def environment():
    fw_commit, fw_dirty, fw_dirty_files = framework_state()
    tmc2 = out('git rev-parse HEAD', cwd=TMC2)
    hm = TMC2 / 'dependencies/HM-18.0'
    hm_patch = TMC2 / 'dependencies/hm-modification/HM-18.0_with_RDO.patch'
    env = dict(
        machine=platform.node(), kernel=platform.release(), python=platform.python_version(),
        cpu=out("grep -m1 'model name' /proc/cpuinfo | cut -d: -f2"), nproc=os.cpu_count(),
        framework_commit=fw_commit, framework_dirty=fw_dirty, framework_dirty_files=fw_dirty_files,
        tmc2_commit=tmc2, tmc2_tag=out('git describe --tags --exact-match', cwd=TMC2),
        tmc2_tracked_changes=out('git status --porcelain --untracked-files=no', cwd=TMC2) or '',
        v3c_cpp_coder=out('git submodule status', cwd=TMC2),
        hm_commit=out('git rev-parse HEAD', cwd=hm),
        hm_patch=dict(file=hm_patch.name, sha256=file_hash(hm_patch) if hm_patch.exists() else None,
                      applied=(hm / 'PATCHED').exists()),
        compiler=dict(cxx=cmake_cache('CMAKE_CXX_COMPILER'), version=out('g++ --version | head -1'),
                      build_type=cmake_cache('CMAKE_BUILD_TYPE'),
                      flags_release=cmake_cache('CMAKE_CXX_FLAGS_RELEASE'),
                      cmake=out('cmake --version | head -1')),
        encoder_sha256=file_hash(TMC2 / ENC), decoder_sha256=file_hash(TMC2 / DEC),
        importance_commit=out('git rev-parse HEAD', cwd=IMP_DIR),
        importance_version=out(f'"{IMP_BIN}" --help 2>&1 | head -1'),
        importance_sha256=file_hash(IMP_BIN),
        gstools_commit=out('git rev-parse HEAD', cwd=GST_DIR),
        metrics_commit=out('git rev-parse HEAD', cwd=MET_DIR),
        libgomp=dict(encoder=bool(out(f'ldd {TMC2 / ENC} | grep -c gomp')),
                     decoder=bool(out(f'ldd {TMC2 / DEC} | grep -c gomp')),
                     importance=bool(out(f'ldd "{IMP_BIN}" | grep -c gomp'))),
        omp_num_threads=os.environ.get('OMP_NUM_THREADS'), conda_prefix=os.environ.get('CONDA_PREFIX'),
        gpu='não usada (V-PCC em CPU)',
    )
    problems = []
    if env['tmc2_commit'] != EXPECTED['tmc2']:
        problems.append(f'TMC2 {env["tmc2_commit"]} != {EXPECTED["tmc2"]}')
    if env['tmc2_tracked_changes']:
        problems.append(f'TMC2 com arquivos versionados modificados: {env["tmc2_tracked_changes"]}')
    if env['importance_commit'] != EXPECTED['importance']:
        problems.append(f'importância {env["importance_commit"]} != {EXPECTED["importance"]}')
    for k in ('metrics', 'gstools'):
        if not (env[f'{k}_commit'] or '').startswith(EXPECTED[k]):
            problems.append(f'{k} {env[f"{k}_commit"]} != {EXPECTED[k]}')
    if env['conda_prefix']:
        problems.append(f'conda ativo ({env["conda_prefix"]}): rode com conda deactivate')
    if not env['hm_patch']['applied']:
        problems.append('HM-18.0 sem o marcador PATCHED')
    return env, problems


# ------------------------------------------------- importância (uma vez por quadro)
def ensure_importance(a, sc):
    """gstools camera + importância do quadro, reaproveitados entre os pontos de taxa
    (README: 'generate scores once per source frame'). Cache por md5 da entrada."""
    d = a.work_root / a.scene / a.frame / 'importance'
    meta_p = d / 'importance.json'
    if meta_p.exists():
        meta = json.loads(meta_p.read_text())
        if meta.get('input_md5') == a.input_md5 and meta.get('threads') == a.imp_threads \
                and Path(meta['scores']).exists() and file_hash(meta['scores']) == meta['scores_sha256']:
            meta['reused'] = True
            return meta
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    sparse = a.input.parent.parent / sc['sparse_dir']
    cam = d / f'{a.frame}.camerpos.ply'
    scores = d / f'{a.frame}.impScores.txt'
    rc, t_cam = timed([GST_BIN, 'camera', f'--input={a.input}', f'--output={cam}',
                       f'--image={sparse / "images.bin"}', f'--camera={sparse / "cameras.bin"}'],
                      d, d / 'gstools_camera.log')
    if rc != 0:
        sys.exit(f'gstools camera falhou (exit {rc}); ver {d / "gstools_camera.log"}')
    rc, t_imp = timed([IMP_BIN, f'--threads={a.imp_threads}', '-a', cam, f'--impScore={scores}',
                       '--downscaleFactor=2'], d, d / 'importance.log')
    if rc != 0:
        sys.exit(f'importância falhou (exit {rc}); ver {d / "importance.log"}')
    meta = dict(input_md5=a.input_md5, threads=a.imp_threads, downscale_factor=2,
                camerpos=str(cam), camerpos_sha256=file_hash(cam),
                scores=str(scores), scores_sha256=file_hash(scores),
                colmap_sha256={f: file_hash(sparse / f) for f in ('cameras.bin', 'images.bin')},
                gstools_camera=t_cam, importance=t_imp, reused=False)
    meta_p.write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    return meta


# ------------------------------------------------------------------ um ponto
def run_point(a, rate, sc, env, imp):
    point = a.results_root / 'vpcc' / a.scene / a.frame / rate
    if point.exists() and not a.force:
        print(f'[{rate}] já existe, pulando (use --force): {point}')
        return
    start = sc['start_frame']
    fid = f'{start:04d}'
    assert a.frame == f'frame_{fid}', f'frame {a.frame} não bate com start_frame {start} do scenes.json'
    work = a.work_root / a.scene / a.frame / rate
    shutil.rmtree(work, ignore_errors=True)
    (work / 'bits').mkdir(parents=True)
    base = f'1F_{a.scene}_{rate}'
    binp = work / 'bits' / f'{base}.bin'
    cfgs = [ANCHOR_CFG, RATE_CFG.format(rate)]

    enc_cmd = [ENC, f'--uncompressedDataPath={a.input.parent}/frame_%04i.ply',
               '--configurationFolder=cfg/gs4/', f'--config={cfgs[0]}', f'--config={cfgs[1]}',
               f'--importanceScoresPath={Path(imp["scores"]).parent}/frame_%04i.impScores.txt',
               f'--startFrameNumber={start}', '--frameCount=1', f'--compressedStreamPath={binp}']
    rc, t_enc = timed(enc_cmd, TMC2, work / 'encode.log')
    if rc != 0:
        sys.exit(f'[{rate}] encode falhou (exit {rc}); ver {work / "encode.log"}')

    raw = work / f'{base}_{fid}.decoded.ply'
    dec_cmd = [DEC, f'--compressedStreamPath={binp}',
               f'--reconstructedDataPath={work}/{base}_%04i.decoded.ply',
               f'--startFrameNumber={start}', '--computeMetrics=0', '--computeChecksum=0']
    rc, t_dec = timed(dec_cmd, TMC2, work / 'decode.log')
    if rc != 0 or not raw.exists():
        sys.exit(f'[{rate}] decode falhou (exit {rc}); ver {work / "decode.log"}')

    # O encoder e o decoder escrevem estatísticas em texto ao lado do .bin
    # (<base>_enc_bitstream.txt, <base>_dec_bitstream.txt). O decoder não as lê: vão para logs/,
    # fora de bitstream/ e da taxa. Qualquer outro arquivo inesperado aborta.
    stats = sorted(p for p in (work / 'bits').iterdir() if p != binp)
    unexpected = [p.name for p in stats if p.name not in (f'{base}_enc_bitstream.txt', f'{base}_dec_bitstream.txt')]
    assert not unexpected, f'arquivos inesperados ao lado do .bin: {unexpected}'
    assert binp.is_file(), f'.bin ausente: {binp}'
    rate_bytes = binp.stat().st_size

    tmp = point.with_name(point.name + '.tmp')
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / 'bitstream').mkdir(parents=True)
    (tmp / 'logs').mkdir()
    shutil.copy2(binp, tmp / 'bitstream' / binp.name)
    for p in stats + [work / 'encode.log', work / 'decode.log']:
        shutil.copy2(p, tmp / 'logs' / p.name)
    conv = to_canonical(raw, tmp / 'decoded.ply')
    manifest = dict(
        method='vpcc', method_version=env['tmc2_commit'], scene=a.scene, frame=a.frame,
        rate_param=dict(type='rate_point', value=rate), conda_env=None,
        rate_source='measured_bitstream',
        codec_params=dict(
            condition='1F-C2 (WG 7 N1646, D4)', profile='HM Main 10 (HM-18.0)',
            cfg={c: file_hash(TMC2 / c) for c in cfgs}, overrides=None,
            importance=dict(commit=env['importance_commit'], downscale_factor=2, threads=a.imp_threads,
                            scores_sha256=imp['scores_sha256']),
            side_info='nenhuma: o decoder lê só o .bin; --startFrameNumber só numera a saída (teste de 01/12)'),
        env=env,
        input=dict(path=str(a.input), md5=a.input_md5, md5_checked=a.md5_checked,
                   colmap_sha256=imp['colmap_sha256'], start_frame=start))
    (tmp / 'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    run = dict(stages=dict(gstools_camera=imp['gstools_camera'], importance=imp['importance'],
                           importance_reused=imp['reused'], encode=t_enc, decode=t_dec),
               rate_bytes=rate_bytes, bitstream_md5=file_hash(binp, 'md5'),
               decoded_raw_md5=file_hash(raw, 'md5'), decoded_canonical_sha256=file_hash(tmp / 'decoded.ply'),
               decoded_conversion=conv,
               note='registro bruto de uma execução, um job por vez; o protocolo de tempo é da T7 (timing.json). '
                    'CPU = delta de RUSAGE_CHILDREN (inclui filhos); pico de RAM = ru_maxrss do job. '
                    'A importância é calculada uma vez por quadro e reaproveitada entre os pontos (README).')
    (tmp / 'run.json').write_text(json.dumps(run, indent=2, ensure_ascii=False))
    if point.exists():
        shutil.rmtree(point)
    tmp.rename(point)
    if not a.keep_work:
        shutil.rmtree(work)
    if env['framework_dirty']:
        print(f'[{rate}] AVISO: framework com cópia suja ({env["framework_dirty_files"]}); ponto vale só como teste')
    print(f'[{rate}] ok: {rate_bytes} B, md5 {run["bitstream_md5"]}, encode {t_enc["wall_s"]} s, '
          f'decode {t_dec["wall_s"]} s, {conv["n"]} splats ({conv["conversion"]}) -> {point}')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--scene', required=True)
    p.add_argument('--rate', required=True, help="'all' ou um de " + ', '.join(RATES))
    p.add_argument('--frame', help='padrão: o frame do scenes.json')
    p.add_argument('--input', type=Path, help='padrão: ~/mpeg/datasets/<cena>/plys/<frame>.ply')
    p.add_argument('--imp_threads', type=int, default=2, help='--threads da importância (README: 2)')
    p.add_argument('--results_root', type=Path, default=HOME / 'mpeg/results')
    p.add_argument('--work_root', type=Path, default=HOME / 'mpeg/scratch/vpcc_adapter')
    p.add_argument('--force', action='store_true')
    p.add_argument('--keep_work', action='store_true', help='mantém a pasta de trabalho (PLY bruto do decoder)')
    p.add_argument('--allow_mismatch', action='store_true', help='só para teste: roda mesmo com versão diferente da travada')
    a = p.parse_args()
    rates = RATES if a.rate == 'all' else [a.rate]
    assert all(r in RATES for r in rates), f'ponto inválido: {a.rate}'
    scenes = json.loads((FRAMEWORK / 'configs/scenes.json').read_text())
    sc = scenes[a.scene]
    a.frame = a.frame or sc['frame']
    a.input = (a.input or HOME / f'mpeg/datasets/{a.scene}/plys/{a.frame}.ply').resolve()
    assert a.input.exists(), f'entrada não encontrada: {a.input}'
    ref = find_md5(a.input)
    a.input_md5 = file_hash(a.input, 'md5')
    a.md5_checked = ref is not None
    if ref and ref != a.input_md5:
        sys.exit(f'md5 da entrada {a.input_md5} difere do oficial {ref}')
    print(f'entrada: {a.input} | md5 {a.input_md5} | conferido: {a.md5_checked}')

    env, problems = environment()
    if problems:
        print('PROBLEMAS DE VERSÃO/AMBIENTE:\n  ' + '\n  '.join(problems))
        if not a.allow_mismatch:
            sys.exit('abortado (versões travadas pela D1/D2)')
    imp = ensure_importance(a, sc)
    print(f'importância: {"reaproveitada" if imp["reused"] else "calculada"} (sha256 {imp["scores_sha256"][:8]}…)')
    for r in rates:
        run_point(a, r, sc, env, imp)


if __name__ == '__main__':
    main()
