from __future__ import annotations

import argparse
import csv
import json
import os
import signal
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path('/home/astral/AI')
CONTROL = ROOT / 'juncture'
EVIDENCE = CONTROL / 'Roadmap/evidence/c336c8d'
WORK = CONTROL / '.juncture-parity-work'
SOURCES = {
    'candidate': ROOT / '.worktrees/juncture-task-status-candidate',
    'reference': ROOT / 'langgraph',
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--only', action='append', default=[])
    args = parser.parse_args()
    inventory = list(csv.DictReader((CONTROL / 'Roadmap/inventory/other.tsv').open(encoding='utf-8'), delimiter='\t'))
    overall_fail = False
    for side in ('candidate', 'reference'):
        env_root = WORK / f'env-langgraph-{side}-locked-cp312'
        python = env_root / 'bin/python'
        langgraph = env_root / 'bin/langgraph'
        fixture = SOURCES[side] / 'libs/sdk-py/integration'
        scratch = CONTROL / f'.juncture-scratch-sdk-programs-postgres-{side}-cp312'
        app = scratch / 'app'
        logs = EVIDENCE / f'sdk-programs-postgres-cp312-{side}'
        if scratch.exists():
            import shutil
            shutil.rmtree(scratch)
        app.mkdir(parents=True)
        logs.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copytree(fixture, app, dirs_exist_ok=True)
        env = os.environ.copy()
        env.update({
            'TMPDIR': str(scratch), 'TEMP': str(scratch), 'TMP': str(scratch),
            'LANGGRAPH_RUNTIME_EDITION': 'postgres',
            'DATABASE_URI': 'postgres://postgres:postgres@127.0.0.1:5443/postgres?sslmode=disable',
            'POSTGRES_URI': 'postgres://postgres:postgres@127.0.0.1:5443/postgres?sslmode=disable',
            'REDIS_URI': 'redis://127.0.0.1:6380',
            'LANGGRAPH_AUTH_TYPE': 'noop', 'LANGSMITH_TRACING': 'false',
            'LANGGRAPH_INTEGRATION_URL': 'http://127.0.0.1:2024',
            'FF_OPTIMIZED_STREAMING': 'true', 'PYTHONUNBUFFERED': '1',
        })
        api_out = (logs / 'api.out.log').open('w', encoding='utf-8')
        api_err = (logs / 'api.err.log').open('w', encoding='utf-8')
        api = subprocess.Popen([str(langgraph), 'dev', '--config', 'langgraph.json', '--no-browser', '--no-reload', '--port', '2024'], cwd=app, env=env, stdout=api_out, stderr=api_err, start_new_session=True)
        ready = False
        for _ in range(120):
            if api.poll() is not None:
                break
            try:
                with urllib.request.urlopen('http://127.0.0.1:2024/ok', timeout=2) as response:
                    ready = response.status == 200
                if ready:
                    break
            except Exception:
                time.sleep(1)
        if not ready:
            api.terminate()
            try:
                api.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(api.pid, signal.SIGKILL)
            api_out.close(); api_err.close()
            raise SystemExit(f'{side} PostgreSQL API did not become ready; see {logs}')
        results = []
        scripts = sorted((app / 'scripts').glob('test_*.py'))
        if args.only:
            wanted = set(args.only)
            scripts = [script for script in scripts if script.name in wanted]
            absent = wanted - {script.name for script in scripts}
            if absent:
                raise SystemExit(f'unknown SDK program scripts: {sorted(absent)}')
        for script in scripts:
            timeout = 60 if script.name == 'test_reconnect.py' else 120
            stdout_path = logs / f'{script.stem}.out.log'
            stderr_path = logs / f'{script.stem}.err.log'
            with stdout_path.open('w', encoding='utf-8') as out, stderr_path.open('w', encoding='utf-8') as err:
                proc = subprocess.Popen([str(python), str(script)], cwd=app, env=env, stdout=out, stderr=err, start_new_session=True)
                try:
                    code = proc.wait(timeout=timeout)
                    status = 'pass' if code == 0 else 'fail'
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    proc.wait()
                    code = None
                    status = 'timeout'
            source_path = f'libs/sdk-py/integration/scripts/{script.name}'
            ids = sorted(row['id'] for row in inventory if row['lane'] == 'program' and row['source'].startswith(source_path + ':'))
            results.append({'script': script.name, 'ids': ids, 'status': status, 'exit_code': code, 'timeout_seconds': timeout, 'stdout': stdout_path.name, 'stderr': stderr_path.name})
            print(f'{side} {script.name}: {status} {ids}', flush=True)
        api.terminate()
        try:
            api.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(api.pid, signal.SIGKILL)
            api.wait()
        api_out.close(); api_err.close()
        side_status = 'pass' if all(item['status'] == 'pass' for item in results) else 'fail'
        receipt = {
            'schema': 'juncture-sdk-integration-program-matrix-v1',
            'pair_commit': 'c336c8dbd3008e124ef0ccc0fe93d92fce177b7e',
            'side': side, 'python': '3.12', 'runtime': 'postgres',
            'postgres_version': '16', 'service_group': 'sdk-integration',
            'graph_fixture': 'libs/sdk-py/integration', 'results': results, 'status': side_status,
        }
        (EVIDENCE / f'sdk-programs-postgres-cp312-{side}.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        if side_status != 'pass':
            overall_fail = True
    return 1 if overall_fail else 0


if __name__ == '__main__':
    raise SystemExit(main())