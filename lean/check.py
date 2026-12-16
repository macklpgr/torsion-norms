"""Rebuild the torsion module with a clean output directory and check axiom reports."""
from pathlib import Path
import argparse
import hashlib
import os
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
MATHLIB = 'f897ebcf72cd16f89ab4577d0c826cd14afaafc7'
LEAN = '797c613eb9b6d4ec95db23e3e00af9ac6657f24b'
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
SOURCES = {f.stem: f for f in ROOT.glob('Height*.lean')}


def order(main):
    visited = set()
    result = []
    def visit(module):
        if module in visited:
            if module not in result:
                raise RuntimeError('cyclic import ' + module)
            return
        visited.add(module)
        for name in re.findall(r'^import (\S+)', SOURCES[module].read_text(), re.M):
            if name.startswith('Height'):
                visit(name)
            elif not name.startswith('Mathlib.'):
                raise RuntimeError('unexpected import ' + name)
        result.append(module)
    visit(main)
    if set(result) != set(SOURCES):
        raise RuntimeError('unlinked module in the source set')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mathlib", type=Path, help="pinned Mathlib checkout with built dependencies")
    args = parser.parse_args()
    lib = args.mathlib.resolve()
    paths = [Path(p).resolve() for p in os.environ.get("LEAN_PATH", "").split(os.pathsep) if p]
    if lib / ".lake/build/lib/lean" not in paths:
        raise RuntimeError("Run under lake env in the Mathlib checkout, as in README.md")
    if any(list(p.glob("Height*.olean")) for p in paths):
        raise RuntimeError("Unexpected local height objects on LEAN_PATH")
    with tempfile.TemporaryDirectory(prefix="height-check-") as work:
        work = Path(work)
        def record(msg):
            print(msg, flush=True)
        def run(*cmd, env=None):
            out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 cwd=work, text=True, env=env)
            if out.returncode:
                record(out.stdout)
                raise RuntimeError(f'failed to run {cmd[0]}')
            return out.stdout.strip()
        env = dict(os.environ, LEAN_NUM_THREADS="1", GIT_OPTIONAL_LOCKS="0")
        build = work / ".build"
        build.mkdir()
        env["LEAN_PATH"] = os.pathsep.join(map(str, [build, *paths]))
        version = run('lean','--version',env=env)
        pin = run('git','-C',str(lib),'rev-parse','HEAD',env=env)
        record(version)
        record('mathlib ' + pin)
        if LEAN not in version or pin != MATHLIB:
            raise RuntimeError('incorrect pin')
        dirty = run('git','-C',str(lib),'status','--porcelain','--untracked-files=no',env=env)
        if dirty:
            raise RuntimeError('uncommitted tracked mathlib changes')
        record('No tracked changes to mathlib. The pinned toolchain and dependency binaries are trusted.')
        files = [ROOT/'check.py']
        snapshots = {p: p.read_bytes() for p in files}
        for file, data in snapshots.items():
            record(hashlib.sha256(data).hexdigest()+'  '+file.name)
        mods = order('HeightTorsion')
        for mod in mods:
            src = SOURCES[mod].read_bytes()
            if re.search(rb'\b(sorry|admit|axiom|native_decide|unsafe|run_tac|implemented_by|extern)\b',src):
                raise RuntimeError(f'check the source of {mod}')
            (work / (mod+'.lean')).write_bytes(src)
            record(hashlib.sha256(src).hexdigest()+'  '+mod+'.lean')
        reports = {}
        for mod in mods:
            record('Checking ' + mod)
            out = run('lean','-j1','-DwarningAsError=true','-o',
                      str(build / (mod+'.olean')),mod+'.lean',env=env)
            if out:
                record(out)
            for line in out.splitlines():
                m = re.fullmatch(r"'([^']+)' depends on axioms: \[(.*)\]",line)
                if not m:
                    raise RuntimeError('unexpected build output ' + line)
                deps = set(m[2].split(', ')) if m[2] else set()
                if deps - ALLOWED:
                    raise RuntimeError('unexpected dependency ' + line)
                reports[m[1]] = deps
        count = sum(len(re.findall(r'^#print axioms ', f.read_text(), re.M)) for f in SOURCES.values())
        if count != len(reports):
            raise RuntimeError('incomplete or duplicate axiom reports')
        for claim in ['Heights.Torsion.square_period','Heights.Torsion.mixed_period',
                      'Heights.Torsion.order_bound','Heights.Torsion.expansion',
                      'Heights.Torsion.even_multiplier','Heights.Torsion.odd_multiplier']:
            if claim not in reports:
                raise RuntimeError('missing axiom report ' + claim)
        for mod in mods:
            if SOURCES[mod].read_bytes() != (work / (mod+'.lean')).read_bytes():
                raise RuntimeError('source changed during replay')
        if set(SOURCES) != {f.stem for f in ROOT.glob('Height*.lean')}:
            raise RuntimeError('source list changed during replay')
        if any(p.read_bytes() != saved for p, saved in snapshots.items()):
            raise RuntimeError('replay tooling changed during replay')
        record(f'PASS. {len(mods)} local modules, {len(reports)} axiom reports.')


if __name__ == '__main__':
    main()

