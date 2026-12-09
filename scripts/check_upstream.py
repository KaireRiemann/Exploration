#!/usr/bin/env python3
"""Verify imported algorithms, reporting the single documented execution adapter."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent.parent
baseline = 'f5865b9c9c39e9d85095555f3e04b4fa349fce40'
def git(*args):
    return subprocess.check_output(['git', '-C', str(root), *args])
files = git('ls-tree', '-r', '--name-only', '-z', baseline).decode().split('\0')
checked, errors = 0, []
adaptations = {'Trajectory/traj_exc/src/traj_exc_node.cpp':
               'MARSIM start-in-hover option and odometry subscription; see patches/upstream-marsim-hover.patch'}
for name in filter(None, files):
    if name in adaptations:
        print('Documented adaptation:', name, '-', adaptations[name])
        continue
    target = root / 'src/Diff_Exploration' / name
    if name == 'README.md':
        target = root / 'docs/upstream/GVP-MREP.README.md'
    if not target.is_file() or target.read_bytes() != git('show', baseline+':'+name):
        errors.append(str(target))
    checked += 1
if errors:
    raise SystemExit('Baseline differences:\n'+'\n'.join(errors))
print('PASS: %d upstream files match byte-for-byte (original README archived).' % checked)
