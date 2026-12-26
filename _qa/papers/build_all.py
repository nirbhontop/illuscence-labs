import subprocess, sys
for b in ['build_canary.py', 'build_mpp.py', 'build_guard.py']:
    r = subprocess.run([sys.executable, b], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print('==', b, 'exit', r.returncode)
    print('\n'.join((r.stdout or '').strip().splitlines()[-4:]))
    if r.returncode != 0:
        print(r.stderr[-1500:])
