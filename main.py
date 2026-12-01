import json,os,urllib.request as U
E=os.getenv("MAKEFUN_ENV_URL");D=((1,1),(-1,1),(1,-1),(-1,-1));DR=((0,1),(2,3),range(4))
XY=[(i%4*2+i//4%2,i//4) for i in range(32)]
def sq(x,y):return y*4+x//2 if 0<=x<8>y>=0 and not x+y&1 else -1
ST=[[sq(x+dx,y+dy) for dx,dy in D] for x,y in XY]
NM=[chr(97+x)+str(y+1) for x,y in XY]
CX=(0,1,2,3,3,2,1,0);A=0x0E0E0E0E;B=0x70707070
BMV=[100+y*y+CX[x]+CX[y]+4*(y==0) for x,y in XY]
WMV=[BMV[sq(7-x,7-y)] for x,y in XY];KV=[200+3*(CX[x]+CX[y]) for x,y in XY]
TT={};K={};NODES=LIMIT=0
Stop=Exception
def upd(b,w,k,s,src,land,mid=-1):
 sb=1<<src;lb=1<<land;king=k>>src&1;mb=mid>=0 and 1<<mid or 0
 b,w=((b&~sb)|lb,w&~mb) if s==0 else (b&~mb,(w&~sb)|lb)
 k=k&~sb&~mb|lb*king;crown=not king and land//4==7-7*s
 return b,w,k|lb*crown,crown
def gen(st):
 b,w,k,s,nc,pl=st;occ=b|w;caps=[]
 def dfs(b,w,k,src,path,val):
  n=len(caps);king=k>>src&1;foe=(w,b)[s];occ=b|w
  for d in DR[2 if king else s]:
   mid=ST[src][d];land=ST[mid][d] if mid>=0 else -1
   if land>=0 and foe>>mid&1 and not occ>>land&1:
    nb,nw,nk,crown=upd(b,w,k,s,src,land,mid);nv=val+100+100*(k>>mid&1);np=path+(land,);ns=(nb,nw,nk,1-s,0,pl+1)
    if crown:caps.append((np,ns,nv+40))
    elif not dfs(nb,nw,nk,land,np,nv):caps.append((np,ns,nv))
  return len(caps)>n
 moves=[];x=(b,w)[s]
 while x:
  l=x&-x;src=l.bit_length()-1;x^=l;dfs(b,w,k,src,(src,),0)
  for d in DR[2 if k>>src&1 else s]:
   land=ST[src][d]
   if land>=0 and not occ>>land&1:
    nb,nw,nk,crown=upd(b,w,k,s,src,land);moves.append(((src,land),(nb,nw,nk,1-s,nc+1,pl+1),crown*40))
 return caps or moves
def sh(x,s):
 return (((x<<4)|((x&A)<<3)|((x&B)<<5)),((x>>4)|((x&A)>>5)|((x&B)>>3)))[s]
def mob(b,w,k,s):
 o=(b,w)[s];return ((sh(o&~k,s)|sh(o&k,0)|sh(o&k,1))&0xFFFFFFFF&~(b|w)).bit_count()
def ev(st):
 b,w,k,s,nc,pl=st;sc=n=0;x=b|w
 while x:
  l=x&-x;i=l.bit_length()-1;x^=l;n+=1
  if b>>i&1:sc+=KV[i] if k>>i&1 else BMV[i]
  else:sc-=KV[i] if k>>i&1 else WMV[i]
 sc+=(mob(b,w,k,0)-mob(b,w,k,1))*3;sc+=sc*(24-n)//48
 return sc*(1-2*s)
def order(moves,ttb,ply):
 return sorted(moves,key=lambda m:(m[0]!=ttb,-m[2]-(m[0]==K.get(ply))*50,m[0]))
def search(st,d,alpha,beta,ply):
 global NODES;NODES+=1
 if NODES>LIMIT:raise Stop
 if st[4]>=40 or st[5]>=400:return 0
 ttb=0;alpha0=alpha;ent=d>0 and TT.get(st[:5])
 if ent:
  ttb=ent[3]
  if ent[0]>=d:
   alpha=max(alpha,ent[1]);beta=min(beta,ent[2])
   if alpha>=beta:return ent[1] if ent[1]>=beta else ent[2]
 moves=gen(st)
 if not moves:return -100000+ply
 if d<1 and moves[0][2]<100:return ev(st)
 best,bp=-10**9,0
 for i,m in enumerate(order(moves,ttb,ply)):
  r=i>2<d and m[2]<100
  sc=-search(m[1],d-1-r,-beta if not i else -alpha-1,-alpha,ply+1)
  if i and alpha<sc<beta or r and sc>alpha:sc=-search(m[1],d-1,-beta,-alpha,ply+1)
  if sc>best:best,bp=sc,m[0]
  alpha=max(alpha,sc)
  if alpha>=beta:
   if m[2]<100:K[ply]=m[0]
   break
 if d>0:TT[st[:5]]=(d,best if best>alpha0 else -10**9,best if best<beta else 10**9,bp)
 return best
def parse(pos,ply):
 a,s,n=pos.split();z=[0]*3
 for i,ch in enumerate(a):
  if ch!=".":z[ch.lower()=="w"]|=1<<i
  if ch.isupper():z[2]|=1<<i
 return *z,s=="w",int(n),ply
def mvname(p):return"".join(NM[i] for i in p)
def choose(g):
 legal=g["legal_moves"]
 if len(legal)<2:return legal[0]
 st=parse(g["position"],g["plies"]);moves=[m for m in gen(st) if mvname(m[0]) in legal]
 if not moves:return legal[0]
 total=(st[0]|st[1]).bit_count();global LIMIT,NODES
 LIMIT=17000 if total<11 else 3000 if st[5]>140 else 4000 if st[5]>80 else 10000-2500*(total>16)
 TT.clear();K.clear();NODES=0
 best=order(moves,0,0)[0]
 try:
  for d in range(1,99):
   alpha=cv=-10**9;cur=0
   for m in order(moves,best[0],0):
    sc=-search(m[1],d-1,-10**9,-alpha,1)
    if sc>cv:cv,cur=sc,m
    alpha=max(alpha,sc)
   best=cur
   if NODES*5>LIMIT*3:break
 except:pass
 return mvname(best[0])
def post(p,b):return json.load(U.urlopen(E+p,data=json.dumps(b).encode()))
def main():
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g)})
if __name__=="__main__":main()
