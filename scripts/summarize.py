import csv,json,statistics,collections, pathlib
root=pathlib.Path(__file__).resolve().parent.parent
rows=collections.defaultdict(list)
checks=collections.defaultdict(set)
for f in sorted((root/'results').glob('*-[12].csv')):
    runtime,round_=f.stem.split('-')
    for n,steps,rep,ns,check in csv.reader(f.open()):
        n,steps,ns=int(n),int(steps),int(ns)
        rows[(runtime,n)].append(ns/steps/1e6)
        checks[n].add(float(check))
assert len(rows)==25 and all(len(v)==10 for v in rows.values()), {str(k):len(v) for k,v in rows.items()}
assert all(len(v)==1 for v in checks.values()), checks
out={}
with (root/'results'/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['runtime','particles','median_ms_per_step','min_ms_per_step','max_ms_per_step','median_steps_per_sec','checksum','samples'])
    for (runtime,n),samples in sorted(rows.items()):
        med=statistics.median(samples)
        w.writerow([runtime,n,med,min(samples),max(samples),1000/med, next(iter(checks[n])),len(samples)])
        out.setdefault(str(n),{})[runtime]=dict(ms=med,steps_per_sec=1000/med,min_ms=min(samples),max_ms=max(samples))
(root/'results'/'summary.json').write_text(json.dumps(out,indent=2))
for n,group in out.items():print(n,', '.join(k+': '+format(v['ms'],'.4f')+'ms' for k,v in sorted(group.items(),key=lambda x:x[1]['ms'])))
