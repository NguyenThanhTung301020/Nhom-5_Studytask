#!/usr/bin/env python3
"""Quét secret trên toàn bộ lịch sử git bằng biểu thức chính quy. Chỉ in vài ký tự đầu của mỗi kết quả.
Chạy ở thư mục gốc của repo: python scripts/quet_secret.py"""
import subprocess,re,collections
P={'khoa rieng (PEM)':r'-----BEGIN [A-Z ]*PRIVATE KEY-----','Google/Firebase API key':r'AIza[0-9A-Za-z_\-]{35}','GitHub token':r'gh[pousr]_[0-9A-Za-z]{36,}|github_pat_[0-9A-Za-z_]{40,}',
'AWS access key':r'AKIA[0-9A-Z]{16}','Slack token':r'xox[baprs]-[0-9A-Za-z-]{10,}','OpenAI/Anthropic key':r'sk-(ant-)?[A-Za-z0-9_\-]{32,}',
'JWT / tunnel token':r'eyJ[A-Za-z0-9_\-]{30,}(\.[A-Za-z0-9_\-]{10,}){0,2}','URL co mat khau':r'[a-z]+://[^/\s:@\'"]+:[^/\s@\'"]{4,}@',
'gan mat khau/khoa':r'(?i)(password|passwd|secret|api[_-]?key|token|mat_?khau)["\']?\s*[:=]\s*["\'][^"\']{6,}["\']'}
P={k:re.compile(v) for k,v in P.items()}
p=subprocess.Popen(['git','log','--all','-p','--no-color','--no-textconv','--format=@@C@@%h'],stdout=subprocess.PIPE)
c=f=''; hits=collections.defaultdict(dict)
for raw in p.stdout:
    l=raw.decode('utf-8','replace').rstrip('\n')
    if l.startswith('@@C@@'): c=l[5:]; continue
    if l.startswith('+++ '): f=l[6:]; continue
    if not l.startswith('+') or 'package-lock' in f: continue
    for k,r in P.items():
        m=r.search(l)
        if m:
            v=m.group(0); hits[k].setdefault((f,v),c)
for k in P:
    d=hits.get(k,{}); print('==',k,len(d))
    files=collections.Counter(f for f,_ in d)
    for fn,n in files.most_common(14):
        ex=next(v for x,v in d if x==fn); cm=next(c for (x,v),c in d.items() if x==fn)
        print('  ',n,fn,cm,ex[:12]+'…')
