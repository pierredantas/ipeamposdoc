import csv, sys
csv.field_size_limit(10**9)
R = list(csv.DictReader(open(sys.argv[1])))
for r in R[int(sys.argv[2]):int(sys.argv[3])]:
    print(f"{r['id']} {r['title'][:120]}\n  {r['abstract'][:300]}")
