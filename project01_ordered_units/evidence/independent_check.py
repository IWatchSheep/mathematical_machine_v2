import zipfile,hashlib,itertools,math,sys
z=zipfile.ZipFile(sys.argv[1]); s=z.read('project01_ordered_units/design/EXPECTED_RESULTS.md').decode().splitlines()
a=[x for x in s if __import__('re').fullmatch(r'\d+\|[\d,]+',x)]; b=[x for x in s if __import__('re').fullmatch(r'\d+\|\d+\|[-\d,]+\|[\d,]+',x)]
A=[];B=[]; pairs=0; bp=0
for n in range(1,9):
 c=sorted(t for k in range(1,n+1) for t in itertools.product(range(1,n-k+2),repeat=k) if sum(t)==n)
 cuts=lambda t:frozenset(itertools.accumulate(t[:-1]))
 sets={cuts(t):t for t in c}; assert len(sets)==2**(n-1)
 for k in range(n):
  for x in itertools.combinations(range(1,n),k):
   bounds=(0,*x,n); assert sets[frozenset(x)]==tuple(y-x for x,y in zip(bounds,bounds[1:]))
 for t in c: A.append(f'{n}|'+','.join(map(str,t)))
 for t in sorted((t for t in c if len(set(t))==1),key=lambda t:t[0]): B.append(f'{n}|{t[0]}|'+(','.join(map(str,sorted(cuts(t)))) or '-')+'|'+','.join(map(str,t)))
 for x,y in itertools.product(sets,repeat=2):
  assert x|y in sets and x&y in sets; bp+=1
for n in range(1,31):
 d=[i for i in range(1,n+1) if n%i==0]
 for x,y in itertools.product(d,repeat=2):
  K=lambda v:set(range(v,n,v))
  assert (K(x)<=K(y))==(x%y==0); assert K(x)&K(y)==K(math.lcm(x,y)); assert n//math.gcd(x,y)==math.lcm(n//x,n//y); pairs+=1
for actual,expected in [(A,a),(B,b)]:
 assert actual==expected;print(len(actual),hashlib.sha256(('\n'.join(actual)+'\n').encode()).hexdigest())
print(sys.version, 'pairs',pairs,'Boolean pairs',bp)
