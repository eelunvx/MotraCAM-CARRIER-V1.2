import pcbnew,math,sys
exec(open('/work/scripts/_find_via_near.py').read().split('res=[]')[0])
# override args parse issue? just recompute for U3.5 net 5V_BUCK
sx0=16.5; sx1=26; sy0=66; sy1=78; R=0.3; C=0.2
res=[]
for iy in range(int((sy0-70)*10),int((sy1-70)*10)+1):
 for ix in range(int((sx0-16)*10),int((sx1-16)*10)+1):
  x=16+ix*0.1; y=70+iy*0.1
  if not (sx0<=x<=sx1 and sy0<=y<=sy1): continue
  if clearance(round(x,2),round(y,2),R,C): res.append((x,y))
print('spots',len(res))
# print right-near candidates sorted x
for x,y in sorted(res,key=lambda p:(p[0],p[1]))[:40]: print(round(x,2),round(y,2))
