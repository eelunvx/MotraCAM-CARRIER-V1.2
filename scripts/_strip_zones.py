import sys
p=sys.argv[1]; s=open(p).read(); out=[]; i=0; depth=0; n=len(s)
while i<n:
 c=s[i]
 if c=='(':
  depth+=1
  if depth==2 and s.startswith('(zone',i):
   # skip this balanced block
   d=0; j=i
   while j<n:
    if s[j]=='(': d+=1
    elif s[j]==')':
     d-=1
     if d==0: break
    j+=1
   i=j+1; depth-=1; continue
  out.append(c)
 elif c==')':
  depth-=1; out.append(c)
 else:
  out.append(c)
 i+=1
open(sys.argv[2],'w').write(''.join(out)); print('stripped')
