#!/usr/bin/env python3
"""Reproduce pinned source dependencies without overwriting local edits."""
import json
import os
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent.parent
repositories = json.loads((root / 'dependencies.lock.json').read_text())['repositories']
for repo in repositories:
    target = root / repo['path']
    if target.exists():
        # Git 2.25's security backport requires a global entry for host-owned
        # bind mounts. Trust only these explicit dependency paths, never '*'.
        if target.stat().st_uid != os.geteuid():
            safe = subprocess.run(['git', 'config', '--global', '--get-all', 'safe.directory'],
                                  text=True, capture_output=True).stdout.splitlines()
            if str(target) not in safe:
                subprocess.run(['git', 'config', '--global', '--add', 'safe.directory', str(target)], check=True)
        revision = subprocess.check_output(['git', '-C', str(target), 'rev-parse', 'HEAD'],
                                           text=True).strip()
        if revision != repo['commit']:
            raise SystemExit('Dependency revision differs from lock: ' + str(target))
        print('Pinned dependency present:', target)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['git', 'clone', '--no-checkout', repo['url'], str(target)], check=True)
        subprocess.run(['git', '-C', str(target), 'checkout', '--detach', repo['commit']], check=True)
    for patch in repo.get('patches', []):
        command = ['git', '-C', str(target), 'apply']
        patch_file = str(root / patch)
        if subprocess.run(command + ['--reverse', '--check', patch_file], capture_output=True).returncode == 0:
            print('Compatibility patch already present:', patch)
        else:
            subprocess.run(command + ['--check', patch_file], check=True)
            subprocess.run(command + [patch_file], check=True)
