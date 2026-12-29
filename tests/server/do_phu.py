#!/usr/bin/env python3
"""Đo độ phủ dòng của API máy chủ (server/*.py) khi chạy TOÀN BỘ kiểm thử tests/server/test_*.

    python -m pip install -r tests/server/do_phu/requirements.txt
    python tests/server/do_phu.py                      # thêm --fail-under 85 để báo lỗi khi độ phủ thấp hơn 85%

Kết quả: in ra màn hình, ghi do-phu/api.txt, do-phu/api.json, do-phu/html/. Mã thoát khác 0 nếu có kiểm thử không đạt.
Kiểm thử chạy API ở tiến trình con, nên `coverage run tests/server/test_x.py` đơn thuần chỉ thấy phần nạp mô-đun (~25%).
Lệnh này đo cả tiến trình con (xem do_phu/sitecustomize.py) và dừng lại nếu phép đo đó không hoạt động."""
import argparse, concurrent.futures, glob, json, os, platform, re, shutil, socket, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
RC = os.path.join(ROOT, '.coveragerc'); OUT = os.path.join(ROOT, 'do-phu')
WINDOWS = os.name == 'nt'
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8', errors='replace')

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 1), help='số tệp kiểm thử chạy cùng lúc (mặc định tối đa 4)')
ap.add_argument('--fail-under', type=float, default=0, help='báo lỗi khi tổng độ phủ thấp hơn mức này (%%)')
args = ap.parse_args()
try:
    import coverage
except ImportError:
    sys.exit('Chưa có coverage. Chạy: python -m pip install -r tests/server/do_phu/requirements.txt')

tmp = tempfile.mkdtemp(prefix='do-phu-')
ENV = dict(os.environ, STUDYTASK_ROOT=ROOT, STUDYTASK_COV_DATA=os.path.join(tmp, 'cov'), COVERAGE_PROCESS_START=RC, PYTHONUTF8='1',
           PYTHONPATH=os.pathsep.join(filter(None, [os.path.join(HERE, 'do_phu'), os.environ.get('PYTHONPATH')])))
os.environ.update({k: ENV[k] for k in ('STUDYTASK_ROOT', 'STUDYTASK_COV_DATA')})     # .coveragerc đọc hai biến này


def preflight():
    """Tắt một tiến trình con đang nạp API bằng terminate(), đúng cách kiểm thử làm: phải còn số liệu."""
    child = f"import sys,time; sys.path.insert(0, {os.path.join(ROOT, 'server')!r}); import webpush; print('ok', flush=True); time.sleep(30)"
    parent = f"import subprocess,sys; p=subprocess.Popen([sys.executable,'-c',{child!r}],stdout=subprocess.PIPE); p.stdout.readline(); p.terminate(); p.wait()"
    d = tempfile.mkdtemp(prefix='do-phu-thu-')
    try:
        subprocess.run([sys.executable, '-c', parent], env=dict(ENV, STUDYTASK_COV_DATA=os.path.join(d, 'cov'), STUDYTASK_DATA=d), timeout=60)
        for f in glob.glob(os.path.join(d, 'cov.*')):
            data = coverage.CoverageData(basename=f); data.read()
            if any(x.replace('\\', '/').endswith('webpush.py') for x in data.measured_files()): return
    finally:
        shutil.rmtree(d, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit('DỪNG: không đo được API ở tiến trình con nên con số sẽ sai (khoảng 25%). Python bản nhúng (embeddable) bỏ qua '
             'PYTHONPATH; hãy dùng Python cài đầy đủ hoặc venv.')


def collect():
    tests = sorted(glob.glob(os.path.join(HERE, 'test_*.py')))
    sh = sorted(glob.glob(os.path.join(HERE, 'test_*.sh')))
    if WINDOWS and sh:
        print('Bỏ qua trên Windows (cần Linux):', ', '.join(map(os.path.basename, sh)), '- độ phủ thấp hơn CI một ít.')
        sh = []
    # tệp chạy lâu nhất đi trước để tổng thời gian ngắn; không ảnh hưởng kết quả
    slow = ('test_seed_curriculum.py', 'test_seed_semester.py', 'test_theses.py', 'test_activities.py', 'test_assign_avatars.py')
    return sorted(tests + sh, key=lambda p: slow.index(os.path.basename(p)) if os.path.basename(p) in slow else len(slow))


def ports_of(path):
    with open(path, encoding='utf-8') as f: return sorted(set(re.findall(r'\b8[78]\d\d\b', f.read())) - {'8787'})


def check_ports(paths):
    """API còn sót từ lần chạy trước giữ cổng thì kiểm thử nói chuyện nhầm với nó: kết quả sai mà không rõ lý do."""
    busy = []
    for p in sorted({p for path in paths for p in ports_of(path)}):
        with socket.socket() as s:
            s.settimeout(0.3)
            if s.connect_ex(('127.0.0.1', int(p))) == 0: busy.append(p)
    if busy:
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit(f"DỪNG: cổng {', '.join(busy)} đang có chương trình khác dùng (thường là API của lần kiểm thử trước chưa tắt). Tắt rồi chạy lại.")


tests_done, locks, guard = [], {}, threading.Lock()


def run(path):
    """Kiểm thử dùng cổng cố định: hai tệp dùng chung cổng không được chạy cùng lúc."""
    with guard: mine = [locks.setdefault(p, threading.Lock()) for p in ports_of(path)]
    for l in mine: l.acquire()
    try:
        t = time.time()
        r = subprocess.run([sys.executable if path.endswith('.py') else 'bash', path], env=ENV, cwd=ROOT, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace', timeout=600)
    except subprocess.TimeoutExpired as e:
        r = subprocess.CompletedProcess(path, 124, (e.stdout or b'').decode('utf-8', 'replace') if isinstance(e.stdout, bytes) else e.stdout or '')
    finally:
        for l in reversed(mine): l.release()
    with guard:
        tests_done.append((os.path.basename(path), r.returncode))
        print(f"{'ĐẠT      ' if r.returncode == 0 else 'KHÔNG ĐẠT'} {os.path.basename(path):36} {time.time() - t:5.1f}s", flush=True)
        if r.returncode: print('\n'.join('    ' + x for x in r.stdout.splitlines()[-25:]), flush=True)


todo = collect(); check_ports(todo); preflight()
t0 = time.time()
with concurrent.futures.ThreadPoolExecutor(max(1, args.jobs)) as ex: list(ex.map(run, todo))

os.makedirs(OUT, exist_ok=True)
os.chdir(ROOT)      # số liệu ghi đường dẫn tuyệt đối (test_submit.sh chạy API từ server/); báo cáo hiện tên tính từ gốc kho mã
cov = coverage.Coverage(config_file=RC)
cov.combine([tmp]); cov.save()
with open(os.path.join(OUT, 'api.txt'), 'w', encoding='utf-8') as f: total = cov.report(file=f)
cov.json_report(outfile=os.path.join(OUT, 'api.json')); cov.html_report(directory=os.path.join(OUT, 'html'))
shutil.rmtree(tmp, ignore_errors=True)
with open(os.path.join(OUT, 'api.json'), encoding='utf-8') as f: js = json.load(f)

vn = lambda x: f'{x:.2f}'.replace('.', ',') + '%'
rows = [(k.replace('\\', '/'), v['summary']) for k, v in js['files'].items()] + [('Tổng cộng', js['totals'])]
failed = sorted(n for n, rc in tests_done if rc)
commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip() or '?'
md = ['## Độ phủ dòng của API máy chủ', '', '| Tệp | Dòng đã chạy / tổng số dòng lệnh | Độ phủ |', '|---|---|---|']
md += [f"| {n} | {s['covered_lines']}/{s['num_statements']} | {vn(s['percent_covered'])} |" for n, s in rows]
md += ['', f'Kiểm thử: {len(tests_done) - len(failed)}/{len(tests_done)} tệp đạt' + (f" (không đạt: {', '.join(failed)})" if failed else '')
       + f'. Commit {commit}, Python {platform.python_version()} ({platform.system()}), coverage {coverage.__version__}, {time.time() - t0:.0f} giây.',
       'Lệnh: `python tests/server/do_phu.py` (cấu hình `.coveragerc`).', '']
print('\n' + '\n'.join(md))
if os.environ.get('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f: f.write('\n'.join(md) + '\n')
if total < args.fail_under: print(f'KHÔNG ĐẠT: độ phủ {vn(total)} thấp hơn mức {vn(args.fail_under)}')
sys.exit(1 if failed or total < args.fail_under else 0)
