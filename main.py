import json,os,urllib.request as U
E=os.environ["MAKEFUN_ENV_URL"];DIRS=((1,1),(-1,1),(1,-1),(-1,-1));DR=((0,1),(2,3),range(4))
XY=[(i%4*2+i//4%2,i//4) for i in range(32)]
def sq(x,y):return y*4+x//2 if 0<=x<8 and 0<=y<8 and not x+y&1 else -1
ST=[[sq(x+dx,y+dy) for dx,dy in DIRS] for x,y in XY]
JP=[[(m,ST[m][d] if m>=0 else -1) for d,m in enumerate(ST[i])] for i in range(32)]
NM=["abcdefgh"[x]+str(y+1) for x,y in XY]
CX=(0,1,2,3,3,2,1,0);ADV=(0,2,5,10,17,27,42,0)
BMV=[100+ADV[y]+CX[x]+CX[y]+4*(y==0) for x,y in XY]
WMV=[BMV[sq(x,7-y)] for x,y in XY];KV=[175+3*(CX[x]+CX[y]) for x,y in XY]
TT={};HIST={};NODES=LIMIT=0
class Stop(Exception):0
def bits(x):
 while x:l=x&-x;yield l.bit_length()-1;x^=l
def upd(b,w,k,s,src,land,mid=-1):
 sb=1<<src;lb=1<<land;king=k>>src&1;mb=mid>=0 and 1<<mid
 b,w=((b&~sb)|lb,w&~mb) if s==0 else (b&~mb,(w&~sb)|lb)
 if king:k=(k&~sb)|lb
 k&=~mb;crown=not king and XY[land][1]==7-7*s
 return b,w,k|lb if crown else k,crown
def gen(st):
 b,w,k,s,nc,pl=st;own=(b,w)[s];occ=b|w;caps=[]
 def dfs(b,w,k,src,path,val):
  found=0;king=k>>src&1;foe=(w,b)[s];occ=b|w
  for d in DR[2 if king else s]:
   mid,land=JP[src][d]
   if land>=0 and foe>>mid&1 and not occ>>land&1:
    found=1;nb,nw,nk,crown=upd(b,w,k,s,src,land,mid);nv=val+(175 if (k>>mid)&1 else 100);np=path+(land,);ns=(nb,nw,nk,1-s,0,pl+1)
    if crown:caps.append((np,ns,nv,1))
    elif not dfs(nb,nw,nk,land,np,nv):caps.append((np,ns,nv,0))
  return found
 for src in bits(own):dfs(b,w,k,src,(src,),0)
 if caps:return caps
 moves=[]
 for src in bits(own):
  for d in DR[2 if k>>src&1 else s]:
   land=ST[src][d]
   if land>=0 and not occ>>land&1:
    nb,nw,nk,crown=upd(b,w,k,s,src,land);moves.append(((src,land),(nb,nw,nk,1-s,nc+1,pl+1),0,crown))
 return moves
def ev(st):
 b,w,k,s,nc,pl=st
 sc=sum(BMV[i] for i in bits(b&~k))+sum(KV[i] for i in bits(b&k))-sum(WMV[i] for i in bits(w&~k))-sum(KV[i] for i in bits(w&k))
 sc+=sc*(24-(b|w).bit_count())//48
 return -sc if s else sc
def order(moves,ttb,s):
 return sorted(moves,key=lambda m:(-(m[2]*10+m[3]*40+HIST.get((s,m[0][0],m[0][-1]),0)+(1000000 if m[0]==ttb else 0)),m[0]))
def search(st,d,alpha,beta,ply):
 global NODES;NODES+=1
 if NODES>LIMIT:raise Stop
 if st[4]>=40:return 0
 moves=gen(st)
 if not moves:return -100000+ply
 if st[5]>=400:return 0
 if d<1 and not moves[0][2]:return ev(st)
 ttb=None;alpha0=alpha;ent=d>0 and TT.get(st)
 if ent:
  ttb=ent[3]
  if ent[0]>=d:
   if not ent[2]:return ent[1]
   if ent[2]==1:alpha=max(alpha,ent[1])
   else:beta=min(beta,ent[1])
   if alpha>=beta:return ent[1]
 best,bp=-10**9,0
 for m in order(moves,ttb,st[3]):
  sc=-search(m[1],d-1,-beta,-alpha,ply+1)
  if sc>best:best,bp=sc,m[0]
  if sc>alpha:alpha=sc
  if alpha>=beta:
   if not m[2]:
    h=(st[3],m[0][0],m[0][-1]);HIST[h]=HIST.get(h,0)+max(d,1)**2
   break
 if d>0:TT[st]=(d,best,(best>=beta)+2*(best<=alpha0),bp)
 return best
def parse(pos,ply):
 a,s,n=pos.split();b=w=k=0
 for i,ch in enumerate(a):
  bit=1<<i
  if ch in"bB":b|=bit
  elif ch in"wW":w|=bit
  if ch.isupper():k|=bit
 return b,w,k,s=="w",int(n),ply
def mvname(p):return"".join(map(NM.__getitem__,p))
def choose(g):
 legal=g["legal_moves"]
 if len(legal)<2:return legal[0]
 st=parse(g["position"],g["plies"]);moves=[m for m in gen(st) if mvname(m[0]) in legal]
 if not moves:return legal[0]
 total=(st[0]|st[1]).bit_count();global LIMIT,NODES
 LIMIT=18000 if st[5]>140 else (70000,42000,26000)[(total>10)+(total>16)]
 TT.clear();HIST.clear();NODES=0
 best=order(moves,None,st[3])[0]
 try:
  for d in range(1,25):
   alpha=cv=-10**9;cur=None
   for m in order(moves,best[0],st[3]):
    sc=-search(m[1],d-1,-10**9,-alpha,1)
    if sc>cv:cv,cur=sc,m
    if sc>alpha:alpha=sc
   best=cur
   if NODES>LIMIT*3//5:break
 except Stop:pass
 return mvname(best[0])
def post(p,b):return json.load(U.urlopen(U.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})))
def main():
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g)})
if __name__=="__main__":main()
