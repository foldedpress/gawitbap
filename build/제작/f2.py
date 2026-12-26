"""2 가위. 색종이 한 장에서 곧은 가위질로만 오려 낸 글자.

규칙
1. 가위질 한 번이 맞닿은 두 조각의 변을 함께 만든다. 그래서 선은 저마다 기울어도 조각 사이의 틈은 어디서나 같다(slit).
2. 속공간은 옆에서 잘라 들어간 가윗밥이다. 좁으면 두 번 잘라 뾰족하게, 넓으면 세 번 잘라 뭉툭하게 끝난다.
3. 곡선도, 꼭 맞는 직각도 없다. 긴 변은 가위를 고쳐 쥔 자리에서 한 번 꺾인다.
4. 기울기와 꺾임은 글자를 씨앗으로 한 난수라 같은 낱자도 글자마다 다르고, 다시 구워도 같다.
"""
import hashlib
from core import *
from han import *
EN,KO,WT='Gawitbap','가윗밥체',900
CLEAN=None      # 가위로 자른 얕은 꺾임이 성격이라 외곽선 다듬기를 끈다
CAP,XH,SB,SP=730,560,37,245      # 대문자 높이, 소문자 높이, 곧은 옆의 여백, 낱말 사이
OPT,DEPTH=.42,90                 # 둥글거나 빈 옆에서 여백을 줄이는 세기와 재는 깊이
ALT=('둘','셋')                    # 같은 글자가 잇따를 때 돌려 쓸 그림. 소금이 다르면 다르게 오려진다
SEED={'꽃둘':3,'꽃셋':4}            # 난수가 못나게 나온 글자만 씨앗을 바꾼다. 대체 그림은 '글둘'처럼 소금을 붙여 적는다
def paper(q,*holes):
    """종이 한 조각: 겉의 여러모꼴과 구멍"""
    p=Path(); P=p.getPen()
    for i,c in enumerate((q,)+holes):
        if (area(c)>0)!=(i==0): c=c[::-1]
        P.moveTo(c[0]); [P.lineTo(a) for a in c[1:]]; P.closePath()
    return p
class ln:
    """가위질 한 번. c를 축으로 k만큼 기운 선이고, 가위를 고쳐 쥔 자리 at에서 d만큼 꺾인다. 부르면 그 자리에서 선이 비키는 폭을 준다"""
    def __init__(s,c,k,at=None,d=0,R=1): s.c,s.k,s.at,s.d,s.R=c,k,at,d,R
    def __call__(s,t): return s.k*(t-s.c)+(s.d*(1-abs(t-s.at)/s.R) if s.at is not None else 0)
    def mid(s,a,b,m=45):
        """a와 b 사이에 꺾인 자리가 있으면 그 자리"""
        return [s.at] if s.at is not None and min(a,b)+m<s.at<max(a,b)-m else []
FLATS=ln(0,0)
def along(q,st,far):
    """꺾은선을 따라 st 간격으로 far까지 찍은 점"""
    o=[]; e=st/2; far=min(far,sum(math.dist(a,b) for a,b in zip(q,q[1:])))
    for a,b in zip(q,q[1:]):
        l=math.dist(a,b)
        while e<l and far>0: o.append(lerp(a,b,e/l)); e+=st; far-=st
        e-=l
    return o
def apart(p,a,b):
    """점과 선분 사이의 거리"""
    d=sub(b,a); l=d[0]**2+d[1]**2; t=max(0,min(1,((p[0]-a[0])*d[0]+(p[1]-a[1])*d[1])/l)) if l else 0; return math.dist(p,lerp(a,b,t))
def tidy(p,e=9):
    """조각을 합치다 생긴 겹친 점과 짧은 턱을 걷어 낸다"""
    r=Path(); P=r.getPen()
    for c in p.contours:
        q=flatten(c); go=True
        while go and len(q)>3:
            go=False; n=len(q); i=min(range(n),key=lambda i:math.dist(q[i],q[(i+1)%n])); j=(i+1)%n
            if math.dist(q[i],q[j])<e: t=lambda k:abs(area([q[k-1],q[k],q[(k+1)%n]])); q.pop(i if t(i)<t(j) else j); go=True; continue
            for i in range(n):
                a,b,d=q[i-1],q[i],q[(i+1)%n]
                if abs(area([a,b,d]))*2<.35*math.dist(a,d): q.pop(i); go=True; break
        P.moveTo(q[0]); [P.lineTo(a) for a in q[1:]]; P.closePath()
    return r
MOVES=[(x,y) for k in range(1,4) for x,y in((k,0),(-k,0),(0,k),(0,-k))]+[(x*i,y*j) for x,y in((1,1),(2,1),(1,2),(2,2)) for i in(1,-1) for j in(1,-1)]
def stiff(q,i):
    """점 i 둘레에서 가위로는 자를 수 없는 곳의 수: 꼭 맞는 수평과 수직, 꼭 맞는 직각"""
    n=len(q); P=[q[(i+k)%n] for k in(-2,-1,0,1,2)]; U=[(b[0]-a[0],b[1]-a[1]) for a,b in zip(P,P[1:])]; L=[math.hypot(*u) for u in U]; r=0
    for u,l in zip(U[1:3],L[1:3]):
        if l>=22 and min(abs(u[0]),abs(u[1]))<(1 if l<170 else 2 if l<340 else 3): r+=1
    for u,v,a,b in zip(U,U[1:],L,L[1:]):
        if min(a,b)>=22 and abs(u[0]*v[0]+u[1]*v[1])<.005*a*b: r+=1
    return r
def settle(p,ox=0,oy=0):
    """정수 자리에 앉히면서 꼭 맞는 수평, 수직, 직각을 한두 눈금 비튼다"""
    r=Path(); P=r.getPen()
    for c in p.contours:
        q=[(round(x-ox),round(y-oy)) for x,y in flatten(c)]; q=[a for i,a in enumerate(q) if a!=q[i-1]]; h=list(q)
        for _ in range(6):
            bad=[i for i in range(len(q)) if stiff(q,i)]
            if not bad: break
            for i in bad:
                k=stiff(q,i); o=q[i]; best=o
                if not k: continue
                for x,y in MOVES:
                    q[i]=(h[i][0]+x,h[i][1]+y); m=stiff(q,i)
                    if m<k: k,best=m,q[i]
                    if not k: break
                q[i]=best
        P.moveTo((q[0][0]+ox,q[0][1]+oy)); [P.lineTo((a[0]+ox,a[1]+oy)) for a in q[1:]]; P.closePath()
    return r
# 낱자가 쓰는 가로획 수(han.py의 표에서 이 벌에 맞게 고친 것)와 가장 빽빽할 때 지킬 속공간 높이(slit의 배수)
INK=dict(INK,**{'ㅅ':1.35,'ㅊ':2.75,'ㅎ':3.15})
LOWS={'ㄱ':2.1,'ㄴ':2.1,'ㄷ':2.1,'ㄹ':4.2,'ㅁ':1.65,'ㅂ':3.5,'ㅅ':1.6,'ㅇ':2,'ㅈ':1.8,'ㅊ':2,'ㅋ':3.3,'ㅌ':4.2,'ㅍ':2.9,'ㅎ':3}
WF=dict(WF,**{'ㅅ':.95,'ㅈ':1,'ㅊ':1})
SHARE={'ㄱ':.36,'ㄴ':.36,'ㄷ':.42,'ㄹ':.49,'ㅁ':.42,'ㅂ':.46,'ㅅ':.42,'ㅇ':.45,'ㅈ':.45,'ㅊ':.47,'ㅋ':.43,'ㅌ':.49,'ㅍ':.46,'ㅎ':.49,'ㄲ':.38,'ㅆ':.4}
POST={'ㄸ':(146,216),'ㄲ':(150,236),'ㅇ':(188,999),'ㅎ':(190,999),'ㅊ':(190,999)}      # 기둥 굵기의 윗한도 (둘일 때, 하나일 때). 기둥에서 던 만큼 닿자가 넓어진다
LONE={'ㄺ>':(1.22,1.2),'ㄶ<':(1.1,1.28),'ㄳ<':(.76,1.05),'ㄵ<':(.8,1.18)}      # 겹받침 속 ㄱㄴ의 (세로, 가로) 굵기. 비면 굵게, 막히면 얇게
def INK_(j): return mx(INK,j)
def ink(p): return abs(sum(area(flatten(c)) for c in p.contours))
class Cut(Han):
    salt=''
    X0,Y0,W,H=35,-100,896,908; ADV=966
    tv,th=242,208; gr,grx=.2,.24; slit,TIGHT=32,28; GAP=.03; fill=.95; vh=1.5; arm=.112; share=True; thin=.62
    UL,UT=.2,.12; kk=.8; rise=.72; hgap=.6; INTO={}; THCAP=1
    tone=0,1,1                 # 짙기는 syl이 스스로 맞춘다
    goal=.685*950*948          # 한 글자의 잉크 넓이
    flex=.82,1.2               # 획 굵기를 늘이고 줄이는 한도
    airy=1.4                   # 획만으로 옅어지지 않는 글자에서 속공간을 넓히는 한도
    air=1; sole=crown=crotch=None; neck=back=0; pair=lone=False; host=flat_r=False; sunk=0; free=True; ringed=flatarm=two=layer=vast=False
    wisp=80; wispy=keen=False      # 골의 끝이 이보다 길게 실처럼 가늘면(너비 4 아래) 그 골만 곧게 다시 자른다
    def syl(s,l,v,t,f=1):
        p=s.fit(l,v,t,f)
        if s.wispy: a,s.slit=s.last; s.keen=True; p=s._one(*a); s.keen=False; del s.slit
        return settle(p,s.X0,s.Y0)
    def fit(s,l,v,t,f=1):
        """층이 넷을 넘게 쌓여 획을 끝까지 굵혀도 먹이 모자라는 글자(활 홍 꽃 않)는 칼금을 좁혀 다시 맞춘다. 획이 가늘어 같은 칼금도 넓게 보이는 글자들이다"""
        p=s._fit(l,v,t,f)
        if not t or INK_(l)+INK_(t)+(CV.get(v,v)[0] in 'ㅗㅛㅜㅠㅡ')<4.7 or ink(p)>s.goal*.975: return p
        s.slit=s.TIGHT
        try: return s._fit(l,v,t,f)
        finally: del s.slit
    def _fit(s,l,v,t,f=1):
        """획 굵기를 먼저, 모자라면 속공간을 움직여 글자마다 같은 짙기로 맞춘다"""
        G=lambda f,a:s._one(l,v,t,f,a)
        p=G(f,1); k=ink(p)
        if not s.goal: return p
        lo,hi=s.flex; lo=.76 if v in 'ㅐㅒㅔㅖㅙㅞ' else .77 if v=='ㅚ' and not t else lo; g=f; e=.5      # 세로획이 넷까지 서는 글자는 획을 더 가늘게 해도 된다
        for _ in range(3):
            if abs(k/s.goal-1)<.012: return p
            n=min(hi,max(lo,g*(s.goal/k)**(1/e)))
            if abs(n-g)<.004: break
            q=G(n,1); kq=ink(q); r=math.log(kq/k)/math.log(n/g); e=min(1.2,max(.35,r)); p,k,g=q,kq,n
        if k<=s.goal*1.012 or g>lo*1.01: return p
        a,e=1,.3
        for _ in range(3):
            n=min(s.airy+(.25 if lo<s.flex[0] else 0),max(1,a*(k/s.goal)**(1/e)))
            if abs(n-a)<.01: break
            q=G(g,n); kq=ink(q); r=-math.log(kq/k)/math.log(n/a); e=min(1,max(.12,r)); p,k,a=q,kq,n
            if abs(k/s.goal-1)<.012: break
        return p
    def _one(s,l,v,t,f,a):
        s.air=a; s.wispy=False; s.last=(l,v,t,f,a),s.slit
        try: return s.draw(s.plan(l,v,t,f))
        finally: s.air=1
    def plan(s,l,v,t,f=1):
        """han.py의 층 나누기를 이 벌의 표로 다시 쓴 것. 네모를 꽉 채우므로 위아래 여백은 없다"""
        H=s.H; S=s.slit; vs=CV.get(v,v); hv=vs[0] if vs[0] in 'ㅗㅛㅜㅠㅡ' else ''; vv=vs[-1] if vs[-1] not in 'ㅗㅛㅜㅠㅡ' else ''; under=hv=='ㅜ' and vv in('ㅓ','ㅔ')
        ty=('RT' if t else 'R') if not hv else ('BT' if t else 'U' if hv in 'ㅜㅠ' else 'B') if not vv else ('MT' if t else 'MU' if hv=='ㅜ' else 'M')
        open_l=last(l) in 'ㄱㅋㅅㅈㅊ' and l!='ㄲ'; T=None
        def solve(th):
            need=lambda c:s._stack(l,hv,t,ty,th,c,under,open_l,T,vv)
            while need(0)['sum']>H: th*=.985
            lo,hi=0,H
            for _ in range(36):
                c=(lo+hi)/2
                if need(c)['sum']>H: hi=c
                else: lo=c
            return th,lo,need(lo)
        th,lo,q=solve(s.th*f); tt=th
        if t:
            top=H*(SHARE.get(t) or (.52 if 'ㄹ' in DBL[t] else .49))*(1 if not hv else .95)
            if q['t']>top: mn=max(q['t']-INK_(t)*th-(q['t']-top),(3.6 if hv and t in 'ㄹㅌ' else mx(LOWS,t))*S*s.air); tt=max(th*.68,min(th,(top-mn)/INK_(t))); T=max(top,INK_(t)*tt+mn); th,lo,q=solve(min(s.th*f,tt*1.45))
        y=s.Y0+H; o=dict(l=l,v=v,t=t,hv=hv,vv=vv,ty=ty,th=th,tt=tt,under=under,open=open_l,c=lo); o['c1']=y; y-=q['l']; o['c0']=y
        if hv:
            y-=q['stub'] if hv in 'ㅗㅛ' else q['g']; o['b1']=y; y-=q['bt']; o['b0']=y
            if hv in 'ㅜㅠ': y-=q['stub']; o['u0']=y
        if t: y-=q['g2']; o['f1']=y; o['f0']=s.Y0
        elif not hv: o['c0']=s.Y0
        elif hv in 'ㅜㅠ': o['u0']=s.Y0
        s._cols(o,f); return o
    vee=property(lambda s:2.1*s.slit*s.air)      # 옆에서 두 번 잘라 들어간 가윗밥의 입
    gap=property(lambda s:1.6*s.slit*s.air)      # 세 번 잘라 끝이 뭉툭한 가윗밥, 구멍
    # ───── 이름 붙은 난수
    def u(s,k,a=0,b=1): return a+(b-a)*int.from_bytes(hashlib.blake2b((s.key+s.salt+'/'+k).encode(),digest_size=6).digest(),'big')/(1<<48)
    def pm(s,k,a,b): v=s.u(k,-1,1); return math.copysign(a+(b-a)*abs(v),v)
    def tilt(s,k,deg,thick,half,sign=0):
        """기울기. deg도를 넘지 않고, 끝에서 비키는 폭이 이웃 획 굵기의 몫을 넘지 않는다"""
        m=min(math.tan(math.radians(deg)),thick/half)*s.u(k,.5,1); return m*(sign or (1 if s.u(k+'±')<.5 else -1))
    # ───── 조각
    def wp(s,q):
        """네모 안에서 그린 점들을 네 가위질(왼, 오른, 아래, 위)을 따라 기울인다"""
        x0,y0,x1,y1=s.bx; L,R,B,T=s.E; o=[]
        for a in q:
            x,y=a[:2]; u=min(1,max(0,(x-x0)/max(1,x1-x0))); v=min(1,max(0,(y-y0)/max(1,y1-y0))); o.append((x+(1-u)*L(y)+u*R(y),y+(1-v)*B(x)+v*T(x)))
        return o
    def nip(s,q,k,still=()):
        """긴 변은 두 번에 나누어 자른다. 이웃 조각과 나눠 갖는 선이면 그 선이 꺾인 자리에서, 제 변이면 제 자리에서 꺾인다"""
        x0,y0,x1,y1=s.bx; w,h=max(1,x1-x0),max(1,y1-y0); L,R,B,T=s.E; o=[]; n=len(q); s.org=[]
        for i in range(n):
            a,b=q[i][:2],q[(i+1)%n][:2]; s.org.append(len(o)); o.append(a); ua,ub,va,vb=(a[0]-x0)/w,(b[0]-x0)/w,(a[1]-y0)/h,(b[1]-y0)/h; f=None
            for F,p,r,ax in((L,ua,ub,1),(R,1-ua,1-ub,1),(B,va,vb,0),(T,1-va,1-vb,0)):
                if max(p,r)<.035: f=F,ax
            if f:
                F,ax=f
                for t in F.mid(a[ax],b[ax]): z=(t-a[ax])/(b[ax]-a[ax]); o.append(lerp(a,b,z))
            else:
                l=math.dist(a,b)
                if l>330 and len(q[i])<3 and i not in still: t=s.u('%s%dt'%(k,i),.22,.78); d=s.pm('%s%dd'%(k,i),4,min(11,l*.015)); u=unit(sub(b,a)); m=lerp(a,b,t); o.append((m[0]-u[1]*d,m[1]+u[0]*d))
        return o
    def bend(s,k,c,K,half,least=330):
        """기운 선에 꺾임을 하나 넣는다"""
        L=2*half; return ln(c,K) if L<least else ln(c,K,c+half*s.pm(k+'at',.08,.55),s.pm(k+'d',4,min(11,L*.0135)),half)
    def threads(s,o):
        """변이 꺾이는 바람에 끝이 실처럼 늘어진 골. 너비 4보다 가는 구간이 wisp를 넘는 골의 끝점이 제 차례로 몇째인지 돌려준다"""
        n=len(o); G=set(s.org); r=[]
        for i,j in enumerate(s.org):
            p,a,b=o[j],o[j-1],o[(j+1)%n]; u,v=sub(a,p),sub(b,p)
            if (j-1)%n in G and (j+1)%n in G or u[0]*v[0]+u[1]*v[1]<=0 or v[0]*u[1]-v[1]*u[0]>=0: continue      # 꺾인 변이 없거나, 뾰족하지 않거나, 골이 아닌 점
            A=[p,a]+([] if (j-1)%n in G else [o[j-2]]); B=[p,b]+([] if (j+1)%n in G else [o[(j+2)%n]]); w=3*sum(min(apart(z,c,d) for c,d in zip(B,B[1:]))<4 for z in along(A,3,360))
            if w>s.wisp: r.append(i)
        return r
    def piece(s,q,*holes,k=''):
        o=s.wp(s.nip(q,k)); z=s.threads(o); s.wispy|=bool(z)
        if z and s.keen: n=len(q); o=s.wp(s.nip(q,k,{e%n for i in z for e in(i-1,i)}))      # 그 골의 두 변만 한 번에 곧게 자른다
        return paper(o,*[s.wp(h) for h in holes])
    def union(s,ps): return orient(tidy(Han.union(s,ps)))
    def straight(s,k): return ('곧게',) if s.layer and k[0] in 'rt' else ()      # 층으로 쌓인 ㄹㅌ의 쐐기는 두 변을 한 번에 곧게 자른다. 입이 좁아 변이 꺾이면 가운데가 막힌다
    def tip(s,k,lo,hi,d,L):
        """가윗밥의 끝. 좁으면 한 점, 넓으면 비스듬한 두 점. (안쪽 자리, 옆을 따라 잰 자리)를 작은 쪽부터"""
        g=hi-lo
        if k[0] in 'rt' or g<.47*L: return [(d,lo+g*s.u(k+'v',.28,.72),*s.straight(k))]
        w=g*(s.u(k+'w',.5,.66) if not s.flatarm else s.u(k+'w',.72,.82)); m=(lo+hi)/2+g*s.pm(k+'m',.02,.08); e=min(L*.12,30); return [(d+s.pm(k+'a',.3,1)*e*.5,m-w/2),(d-s.pm(k+'a',.3,1)*e*.5,m+w/2)]
    # ───── 닿자. 점은 반시계로 적는다
    def dims(s,b): x0,y0,x1,y1=b; return x0,y0,x1,y1,x1-x0,y1-y0,s.slit
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); dx={'R':.2,'RT':.17,'R2':.24,'RT2':.2}.get(pos,.045)*w; tv*=1.24 if s.lone and pos in('B','U') else 1; s.leg=lambda y:x1-tv/2-dx*(y1-y)/h; s.heel=x1-dx-tv*1.05; th=min(th*(1.22 if pos=='R2' else 1.08 if s.lone and pos in('B','U') else 1),h*.62)
        return [s.piece([(x1-dx-tv*1.05,y0),(x1-dx,y0),(x1,y1),(x0,y1),(x0+w*.015,y1-th*1.08),(x1-tv-dx*th/h,y1-th*.93)],k='g')]
    def jk(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); dx={'R':.2,'RT':.17}.get(pos,.045)*w; X=lambda y:x1-tv-dx*(y1-y)/h
        v=s.vee*(1.32 if pos[:1]=='R' else 1); tv=min(tv,w*.44) if pos=='RT' else tv; s.heel=x1-dx-tv*1.05; t=min(th,(h-v-1.75*S)*.5); g=max(v,min(t*.7,(h-2*t)*.42)); a=y1-t+g*.12;      # 가로모임에서는 칼집을 넓고 깊게 넣어 ㄱ과 갈리게 한다
        c=y1-t-g*.88; e=c-t; s.leg=lambda y:x1-tv/2-dx*(y1-y)/h
        return [s.piece([(x1-dx-tv*1.05,y0),(x1-dx,y0),(x1,y1),(x0,y1),(x0+w*.015,a),(X(a)+tv*.04,a-g*s.u('kv',.3,.7)),(x0+w*.02,c),(x0+w*.035,e-t*.04),(X(e),e+t*.05)],k='k')]
    def lift(s,th,h):
        """가로모임 ㄴ의 팔은 끝을 들어 올려 비스듬히 자른다. 흰 곳의 밑이 뾰족해진다"""
        return min(th*.36,(h-th)*.16)*s.u('nu',.85,1.15)*(.72 if s.flat_r else 1)
    def jn(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); th=min(th,h*.66); up=s.lift(th,h)*(.1 if pos=='RT' and s.flat_r else 1) if pos[:1]=='R' else 0; th*=.9 if pos=='RT' and s.flat_r else 1; tv*=1.2 if pos in('B','U') else 1; return [s.piece([(x0,y0),(x1,y0),(x1-w*.012,y0+th*1.08+up),(x0+tv*.96,y0+th*.93-up*.12),(x0+tv*1.05,y1),(x0+w*.01,y1)],k='n')]
    def jd(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); g=max(s.vee,(h-2*th)*(1.2 if h-2*th<.5*(w-tv) else 1),h*.42 if pos=='RT' else h*.33 if pos=='U' else 0); lo=y0+(h-g)*.51; hi=lo+g; i=w*s.u('di',.01,.05)
        s.flatarm=pos[-1:]=='2' and g>w; t=s.tip('d',lo,hi,x0+tv,w-tv); s.flatarm=False; return [s.piece([(x0,y0),(x1,y0),(x1-w*.02,lo),*t,(x1-i,hi),(x1-i*.4,y1),(x0,y1)],k='d')]
    def mouth(s,h,th,d):
        """ㄹㅌ의 옆구리에 찔러 넣는 가윗밥의 입. 쐐기라서 칸보다 넓게 여는데, 층으로 쌓인 글자에서는 줄무늬가 되지 않게 칸만큼만 연다"""
        g=(h-3*th)/2; k=1.34 if g*1.34<.62*d else 1.15
        if s.layer: return max(1.75*s.slit*s.air,g*(1+(k-1)*min(1,max(0,g/s.slit-2)/1.2)))
        return max(s.vee,g*k*(1+.42*(s.air-1)))
    def jt(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); g=s.mouth(h,th,w-tv); t=(h-2*g)/3; a=y0+t; c=y1-t-g; i=w*s.u('ti',.03,.07); z=s.straight('t')
        return [s.piece([(x0,y0),(x1,y0),(x1-w*.012,a,*z),*s.tip('t1',a,a+g,x0+tv,w-tv),(x1-i-s.back,a+g),(x1-i-s.back,c,*z),*s.tip('t2',c,c+g,x0+tv,w-tv),(x1-w*.02,c+g),(x1-w*.01,y1),(x0,y1)],k='t')]
    def jr(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); g=s.mouth(h,th,w-tv); t=(h-2*g)/3; a=y0+t; c=y1-t-g; z=s.straight('r')
        return [s.piece([(x0,y0),(x1,y0),(x1-w*.012,a,*z),*s.tip('r1',a,a+g,x0+tv,w-tv),(x1-w*.015,a+g),(x1,y1),(x0,y1),(x0+w*.012,c+g,*z),*s.tip('r2',c,c+g,x1-tv,w-tv)[::-1],(x0+w*.015,c)],k='r')]
    def slot(s,k,x0,y0,x1,y1):
        """ㅁㅂㅍ의 구멍: 네 번 잘라 낸 쐐기. 긴 쪽을 따라 한쪽이 넓다"""
        w,h=x1-x0,y1-y0; z=min(1,max(0,(min(w,h)/s.slit-3)/2)); f=s.pm(k+'f',.16+.28*z,.34+.22*z); g=s.pm(k+'g',.03,.07); c,m=(x0+x1)/2,(y0+y1)/2
        if h>w: a,b=w/2*(1+f),w/2*(1-f); e=min(w*.3,h*.08)*s.pm(k+'e',.5,1); return [(c-a,y0+e/2),(c+a,y0-e/2),(c+b+w*g,y1+e/3),(c-b+w*g,y1-e/3)]
        a,b=h/2*(1+f),h/2*(1-f); e=min(h*.4,w*.08)*s.pm(k+'e',.5,1); return [(x0+e/2,m-a),(x1+e/3,m-b+h*g),(x1-e/3,m+b+h*g),(x0-e/2,m+a)]
    def jm(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); gx=max(s.gap*1.1,min(w-2*tv,w*.4),w*.285 if s.two and pos[:1]=='R' else w*.23 if pos=='RT' else 0); gy=max(s.gap*1.02,min(h-2*th,h*(.665 if pos=='R' else .62)),h*.36 if pos=='RT' else h*.26 if pos=='BT' else 0); z=max(0,1-S*S*22/(gx*gy)); gx*=1-.16*z; gy*=1-.04*z; c,m=(x0+x1)/2,(y0+y1)/2; i=w*s.u('mi',.0,.045)
        return [s.piece([(x0+(i if s.u('mj')<.5 else 0),y0),(x1,y0),(x1,y1),(x0+(i if s.u('mj')>=.5 else 0),y1)],s.slot('m',c-gx/2,m-gy/2,c+gx/2,m+gy/2),k='m')]
    def jb(s,b,tv,th,pos):
        """위에서 깊게 잘라 들어간 가윗밥 하나, 그 밑에 구멍 하나"""
        x0,y0,x1,y1,w,h,S=s.dims(b); gx=max(s.gap*1.3,min(w-2*tv,w*.42),w*(.285 if s.two and pos[:1]=='R' else .32 if pos=='RT' else .2)); c=(x0+x1)/2; g=max(s.gap*2.2,h-2*th,min(h*.44,w*.62)); up=g*(.6 if pos!='RT' else .66); lo=g-up; t=(h-g)/2; a=min(gx*(.26 if gx<w*.3 else .14),S)
        T=[(c+gx/2+a,y1),*[(y,x) for x,y in s.tip('b',c-gx/2,c+gx/2,y1-up,up*1.2)][::-1],(c-gx/2-a,y1)]
        return [s.piece([(x0,y0),(x1,y0),(x1,y1),*T,(x0,y1)],s.slot('bh',c-gx/2,y0+t,c+gx/2,y0+t+lo),k='b')]
    def bb(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); g=max(s.gap*2.2,h-2*th); up=g*.6; lo=g-up; t=(h-g)/2; z=pos=='RT'; gx=max(s.gap*.95,w*(.135 if z else .11)); up=min(up*(1.55 if z else 1.25),up+t*(.5 if z else .3)); T=[]; H=[]
        for n,c in enumerate((x1-w*(.31 if z else .335),x0+w*(.31 if z else .335))): T+=[(c+gx*.64,y1),(c+gx*s.u('B%d'%n,-.25,.25),y1-up),(c-gx*.64,y1)]; H.append(s.slot('Bh%d'%n,c-gx/2,y0+t,c+gx/2,y0+t+lo))
        return [s.piece([(x0,y0),(x1,y0),(x1,y1),*T,(x0,y1)],*H,k='B')]
    def leaf(s,k,cx,cy,l,w,deg):
        """ㅇ의 구멍: 가위 끝으로 서너 번 찔러 낸 길쭉한 잎"""
        a=math.radians(deg); u=(math.cos(a),math.sin(a)); n=(-u[1],u[0]); z=.13 if s.ringed else .22; t1,t2=s.u(k+'1',-z,z),s.u(k+'2',-z,z); f=s.u(k+'3',.38,.62) if s.ringed else s.u(k+'3',.36,.64); P=lambda t,h:(cx+u[0]*l*t+n[0]*w*h,cy+u[1]*l*t+n[1]*w*h)
        return [P(-.5,0),P(t1,-f),P(.5,0),P(t2,1-f)]
    def jo(s,b,tv,th,pos):
        """일곱에서 아홉 모의 고르지 않은 여러모꼴. 목이 붙는 쪽은 목보다 조금 좁게 모아 턱이 지지 않게 한다"""
        x0,y0,x1,y1,w,h,S=s.dims(b); r=w/h; k='o'+pos; F=lambda n,a,c:s.u(k+n,a,c); wd=max(0,min(.13,(r-1.2)*.1))
        u=(.115 if s.ringed else .05) if s.layer else .07 if s.ringed else 0; tw,bw=F('tw',.29,.42)+wd+u,F('bw',.29,.42)+wd+u; lh,rh=F('lh',.22,.36)+u,F('rh',.22,.36)+u; tc,bc=.5+s.pm(k+'tc',.01,.07),.5+s.pm(k+'bc',.01,.07); lc,rc=.5+s.pm(k+'lc',.01,.08),.5+s.pm(k+'rc',.01,.08)
        X=lambda t:x0+w*t; Y=lambda t:y0+h*t; bl,br=s.sole or (X(bc-bw/2),X(bc+bw/2)); tl,tr=s.crown or (X(tc-tw/2),X(tc+tw/2)); one=F('one',0,3)
        if (s.flat_r or s.ringed) and one>2: one-=2
        def bow(p,q,n):
            """두 점 사이의 귀를 한 번 더 꺾어 둥글린다"""
            m=lerp(p,q,F(n+'m',.42,.58)); u=unit(sub(q,p)); e=min(w,h)*F(n+'e',.07,.1); return [(m[0]+u[1]*e,m[1]-u[0]*e)]
        B1,B2,T1,T2=(bl,y0),(br,y0),(tr,y1),(tl,y1)
        q=[B1,B2]
        if one>2: R=(x1,Y(rc)); q+=bow(B2,R,'a')+[R]+bow(R,T1,'b')
        else: q+=[(x1,Y(rc-rh/2)),(x1,Y(rc+rh/2))]
        q+=[T1,T2]
        if 1<one<=2: L=(x0,Y(lc)); q+=bow(T2,L,'c')+[L]+bow(L,B1,'d')
        else: q+=[(x0,Y(lc+lh/2)),(x0,Y(lc-lh/2))]
        gx,gy=w-2*tv,h-2*th; c,m=(x0+x1)/2+w*s.pm(k+'hx',0,.02),(y0+y1)/2; fat=lambda g,n:max(S*1.9*s.air,min(g,S*n*(1+.7*(s.air-1))))
        if r>1.2: g=max(fat(gy,3),min(h*(.195 if s.ringed else .175),S*3.3)); l=max(min(gx*1.08,w*(.6 if r>2.4 else .66)),w*(.48 if s.ringed else .43),g*1.9); hole=s.leaf(k,c,m,l,g,s.pm(k+'d',1.5,min(9,math.degrees(math.atan(g/l))*.6)))
        elif r<.84: g=max(fat(gx,3),min(w*.215,S*2.5)); l=max(min(gy*1.05,h*.6),h*.36,g*1.9); hole=s.leaf(k,c,m,l,g,90+s.pm(k+'d',2,8))
        elif s.ringed: g=max(S*2.2*s.air,min(gx,gy,S*2.8),min(min(w,h)*.19,S*3)); l=max((w if r>.98 else h)*.5,g*1.8); hole=s.leaf(k,c,m,l,g,s.pm(k+'d',5,16) if r>.98 else 90+s.pm(k+'d',5,16))
        else: z=min(w,h); g=max(S*1.9*s.air,min(gx,gy,S*2.6),z*.135); l=max(z*s.u(k+'l',.49,.53),g*1.8); hole=s.leaf(k,c,m,l,g,s.pm(k+'d',30,62))
        return [s.piece(q,hole,k=k)]
    def feet(s,x0,y0,x1,y1,ax,t,tv,th,k,up=0,pos=''):
        """ㅅ의 두 다리. 목(너비 t)에서 갈라져 내려와 끝에서 벌어진다. 가랑이는 밑에서 두 번 잘라 낸 쐐기. (오른쪽 바깥, 왼쪽 바깥) 점을 돌려준다"""
        w,h=x1-x0,y1-y0; S=s.slit; g=max(1.6*S,min(w-2.1*tv,w*.44),w*(.36 if s.host else .42) if s.host or s.vast else w*(.34 if pos=='RT' else .27) if h<w*.8 else 0); f=(w-g)/2; c=x0+f+g/2+(ax-(x0+x1)/2)*.6; flat=h<w*.75; cr=max(min(h*(.42 if flat else .46),h-th*.95),h*(.59 if s.vast else .42 if pos=='RT' else .3)); fo=max(h*.12,min(h*.34,th*(.62 if flat else .5)))+up
        e=s.pm(k+'e',.004,.02)*w; s.crotch=s.wp([(x0+f+e,y0),(c+e,y0+cr),(x1-f+e,y0)])
        m=('곧게',) if s.host else (); return [(x0,y0),(x0+f+e,y0)+m,(c+e,y0+cr)+m,(x1-f+e,y0),(x1,y0),(x1-w*.008,y0+fo)],[(x0+w*.008,y0+fo*1.08)]
    def js(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); ax=(x0+x1)/2+w*s.pm('sx',.01,.04); t=max(min(tv*(1.02 if not s.flat_r else .9),w*.52),w*.33 if h<w*.75 else 0); n=min(h*(.28 if h<w*.75 else .36),th*.8); up=0
        if pos=='T': up=h*.15; n*=.74      # 받침은 어깨를 올려 꼭지 양옆의 흰 세모를 줄인다
        elif pos in('BT','U') or s.pair: up=h*.11; n*=.84
        if s.crown: ax=sum(s.crown)/2; t=s.crown[1]-s.crown[0]      # ㅜ의 기둥이 그대로 꼭지가 되어 보까지 올라간다
        A,B=s.feet(x0,y0,x1,y1,ax,t,tv,th,'s',up); y=y1+s.neck
        return [s.piece(A+[(ax+t*.47,y1-n*.9),(ax+t*.52,y),(ax-t*.48,y),(ax-t*.52,y1-n*1.1)]+B,k='s')]
    def jj(s,b,tv,th,pos,knob=0):
        x0,y0,x1,y1,w,h,S=s.dims(b); ax=(x0+x1)/2+w*s.pm('jx',.01,.03); y2=y1-knob; hh=y2-y0; t1=min(th,hh*.42); t=min(tv*(.98 if not s.flat_r else .86),w*.5); A,B=s.feet(x0,y0,x1,y2-t1,ax,t,tv,th,'j',(hh-t1)*.13 if pos in('BT','U') else 0,pos); i=w*.012
        q=A+[(ax+t*.5,y2-t1*1.03),(x1-i,y2-t1*.95),(x1-i*2,y2)]
        if knob: kw=w*s.u('kw',.46,.58); c=(x0+x1)/2+w*s.pm('kc',.01,.05); q+=[(c+kw*.5,y2),(c+kw*.46,y1),(c-kw*.48,y1),(c-kw*.5,y2)]
        return [s.piece(q+[(x0+i,y2),(x0+i*1.5,y2-t1*1.05),(ax-t*.5,y2-t1*.97)]+B,k='j')]
    def knob(s,th,h): return max(th*.46,min(h*.14,th*.66),s.slit*1.2)
    def jch(s,b,tv,th,pos): return s.jj(b,tv,th,pos,s.knob(th,b[3]-b[1])*1.2)      # 꼭지를 또렷이 세워 ㅈ과 갈리게 한다
    def jh(s,b,tv,th,pos):
        x0,y0,x1,y1,w,h,S=s.dims(b); k=s.knob(th,h); t=min(th*.85,(h-k-S)*.34); y2=y1-k; kw=w*s.u('hw',.46,.6); c=(x0+x1)/2+w*s.pm('hc',.01,.05); X=(x0+x1)/2; K=s.bend('hK',X,s.tilt('hK',2,t*.12,w/2),w/2); bx,E=s.bx,s.E
        s.bx=(x0,y2-t,x1,y1); s.E=(E[0],E[1],K,E[3]); lid=s.piece([(x0,y2-t),(x1,y2-t),(x1-w*.01,y2),(c+kw*.5,y2),(c+kw*.46,y1),(c-kw*.48,y1),(c-kw*.5,y2),(x0+w*.012,y2)],k='h')
        i=w*.02; s.bx=(x0+i,y0,x1-i,y2-t-S); s.E=(E[0],E[1],E[2],K); cr,s.crown=s.crown,None; s.ringed=True; r=s.jo(s.bx,tv,min(th,(s.bx[3]-y0-1.9*S)/2),pos); s.ringed=False; s.crown=cr; s.bx,s.E=bx,E; return [lid]+r
    def jp(s,b,tv,th,pos):
        """두 가로획 사이에 기둥 둘. 옆구리는 세 번 잘라 파고(납작하면 두 번), 가운데는 쐐기 하나. 폭 풍처럼 받침 위에 얹히면 납작해도 뭉툭하게 파서 쪽의 ㅉ과 갈리게 한다"""
        x0,y0,x1,y1,w,h,S=s.dims(b); g=max(s.gap*1.15,h-2*th,min(h*(.27 if pos!='BT' else .32),S*(3.4 if pos!='BT' else 4))); lo=y0+(h-g)*.5; hi=lo+g; c=(x0+x1)/2; f=max(s.gap*.9,w*.1); e=max(S*1.4,min(w*.19,(w-f-1.5*tv)/2)); z=min(g*.07,14)
        def bay(k,x,d):      # 옆구리. d는 안쪽으로 가는 방향
            if g<e*1.15 and pos!='BT': return [(x,lo-z),(x+d*max(e*1.1,w*.26),lo+g*s.u(k+'t',.34,.66)),(x,hi+z)]
            a=s.pm(k+'a',.02,.1)*e; return [(x,lo-z),(x+d*(e+a),lo+g*s.u(k+'l',.05,.12)),(x+d*(e-a),hi-g*s.u(k+'h',.05,.12)),(x,hi+z)]
        return [s.piece([(x0,y0),(x1,y0),*bay('pr',x1,-1),(x1-w*.015,y1),(x0+w*.015,y1),*bay('pl',x0,1)[::-1]],s.slot('p',c-f/2,lo,c+f/2,hi),k='p')]
    # ───── 쌍자음, 겹받침
    def double(s,j,b,tv,th,pos):
        x0,y0,x1,y1=b; a,c=DBL[j]
        if j=='ㅃ': return s.bb(b,tv,th,pos)
        if j in 'ㅆㅉ': return s.ss(j,b,tv,th,pos)
        if j=='ㄲ' and pos in('R','A'): return s.gg(b,tv,th,pos)
        m,n=s.split(j,b,tv,pos); tv=min(tv,(m-x0)*((.53 if s.two else .56) if pos[:1]=='R' else .66)) if j=='ㄲ' else min(tv,(m-x0)*(.44 if y1-y0>(m-x0)*1.2 else .56)) if j=='ㄸ' else tv; ya=y0+(y1-y0)*.135 if j=='ㄲ' and pos=='R' else y0; bx,E=s.bx,s.E; M=s.bend('M'+j,(y0+y1)/2,s.tilt('M'+j,3,tv*.12,(y1-y0)/2),(y1-y0)/2); key=s.key
        s.bx=(x0,ya,m,y1); s.E=(E[0],M,E[2],E[3]); s.key=key+'<'; mv,mh=LONE.get(j+'<',(1,1)); up=j=='ㄸ' and pos=='R'; td=min(th*(1.15 if up else 1),(y1-y0)*(.352 if up else .335)); r=s.jamo(a,s.bx,tv*mv*(.88 if up else 1),th*mh if j!='ㄸ' else td,pos+'2'); s.bx=(n,y0,x1,y1); s.E=(M,E[1],E[2],E[3]); s.key=key+'>'; mv,mh=LONE.get(j+'>',(1,1)); r+=s.jamo(c,s.bx,tv*mv,th*mh if j!='ㄸ' else td,pos+'2'); s.bx,s.E,s.key=bx,E,key; return r
    def gg(s,b,tv,th,pos):
        """까 깨 꺼 끼의 ㄲ: 한 지붕에서 다리 둘. 첫 다리의 오른쪽 가위질이 지붕 위까지 이어져 가위집이 되고, 거기서 두 ㄱ이 갈린다. 다리는 둘 다 왼쪽으로 쓸리고 첫 다리가 조금 짧다"""
        x0,y0,x1,y1,w,h,S=s.dims(b); d=w*s.u('gd',.145,.18); k=d/h; W=w-d; t=min(th*.93,h*.26); r=h*s.u('gr',.058,.078); l2=min(tv,W*.39)*s.u('g2',.97,1.03); l1=min(tv*.88,W*.342)*s.u('g1',.97,1.03); y=y1-t; e=s.pm('ge',5,11)
        a=x0+max(k*(h-t-r)*s.u('ga',.84,1.06),54); c=max(x0+l1+k*(h-t-r)*s.u('gc',.95,1.15),a+l1*.94); m=x1-d-l2+k*(h-t)*s.u('gm',.86,1.04); n=x0+l1+k*(h-r)+S*.1; z=S*s.u('gz',1,1.25)
        return [s.piece([(x1-d-l2,y0),(x1-d,y0),(x1,y1),(n+z,y1),(n+z*s.u('gn',.35,.75),y1-t*s.u('gt',.46,.56)),(n,y1),(x0,y1),(x0+w*.006,y+s.pm('gy',2,7)),(a,y+t*.05),(x0,y0+r+e),(x0+l1,y0+r-e),(c,y-t*.01),(m,y+t*.05)],k='G')]
    def ss(s,j,b,tv,th,pos):
        """두 ㅅ이 가운데 발을 나눠 갖는다. 위에서 한 번, 밑에서 두 번 가위집을 낸다"""
        x0,y0,x1,y1,w,h,S=s.dims(b); z=j=='ㅉ'; up=pos in('RT','BT','MT'); t1=min(th,h*(.34 if up else .38)) if z else 0; y2=y1-t1; hh=y2-y0; g=max(1.5*S*s.air,(w-3.1*tv)/2,w*.125 if up else 0); f=(w-2*g)*.31; m=w-2*g-2*f; cr=hh*.5; fo=max(hh*.1,min(hh*.28,th*.4)); t=min(tv*1.02,w*.24)
        a1,a2=x0+w*.27,x1-w*.26; c1,c2=x0+f+g/2,x1-f-g/2; e=S*.2*s.pm('se',.3,1); dn=max(1.5*S,hh*.42)
        n=s.sunk; i=m*.05 if n else 0; q=[(x0,y0),(x0+f,y0),(c1+e,y0+cr),(x0+f+g+i,y0-n),(x1-f-g-i,y0-n),(c2+e,y0+cr*.94),(x1-f,y0),(x1,y0),(x1-w*.006,y0+fo)]; mid=(a1+a2)/2
        if not z: return [s.piece(q+[(a2+t*.48,y1-hh*.3),(a2+t*.5,y1),(a2-t*.46,y1),(mid+e,y1-dn),(a1+t*.5,y1),(a1-t*.48,y1),(a1-t*.5,y1-hh*.32),(x0+w*.006,y0+fo)],k='S')]
        s.crotch=None; i=w*.01
        return [s.piece(q+[(a2+t*.5,y2),(x1-i,y2),(x1-i*2,y1),(x0+i,y1),(x0+i*2,y2),(a1-t*.5,y2),(x0+w*.006,y0+fo)],[(a1+t*.5,y2),(mid+e,y2-dn),(a2-t*.46,y2)],k='S')]
    # ───── 홀자
    def inner(s,o,C): return C[2]-(C[2]-C[0])*.045-o['tc']*1.05-s.slit
    def posts(s,o,C):
        """짧은 기둥의 (가운데, 굵기, 끝이 좁아지는 폭). 닿자보다 먼저 정해 두어 ㅇ의 밑변과 맞춘다"""
        l,t,hv,vv,th=o['l'],o['t'],o['hv'],o['vv'],o['th']; x0,x1=o['hx0'],o['hx1']; w=x1-x0; S=s.slit; j=last(l)
        if hv in ('','ㅡ'): return []
        tv=min(o['cap'],o['tv'],th*1.6); two=hv in 'ㅛㅠ'; mid=((C[0]+C[2])/2 if vv else (x0+x1)/2)+w*s.pm('pc',.004,.022)
        if two: z=.31 if hv=='ㅛ' and j in 'ㅇㅎ' else .29 if hv=='ㅛ' or t=='ㅇ' else .265; tv=min(tv*.9,w*(.22 if l=='ㅅ' and not t else .2 if z<.31 else .21)); xs=[x0+w*z,x1-w*z]      # 둘을 멀찍이 세워 하나인 ㅗㅜ와 갈리게 한다
        else: tv=min(max(tv,w*((.36 if l=='ㅅ' else .32) if hv=='ㅜ' and not t else 0)),w*(.36 if vv and j in 'ㅇㅎ' else .42)); xs=[mid]
        if hv in 'ㅗㅛ' and j in 'ㄱㅋ' and l not in DBL:
            a=C[0]+(S*.5 if vv else 0); e=s.inner(o,C); r=e-a
            if two: tv=min(tv,(r-S*2.9)*.42); xs=[a+r*.21,e-tv*.56]
            else: tv=min(tv,max(r*.53,min(r*.62,150))); xs=[a+r*.52]
        if o['under']: r=o['s1']-o['arm']-S-x0; tv=min(max(tv,r*.32) if t else tv,r*.62); xs=[x0+r*.5]
        elif hv=='ㅜ' and t and not vv: tv=min(tv,w*.22); xs=[xs[0]]
        if hv=='ㅜ' and t=='ㄴ' and not o['under']: a=max(xs[0]-tv/2,o['fx0']+o['tf']*1.05+S*1.75); c=min(max(xs[0]+tv/2,a+tv*.9),x1-S*2); tv=c-a; xs=[(a+c)/2]      # ㄴ의 기둥을 비켜 선다
        return [(x,tv,tv*s.pm('f%d'%n,.03,.07)) for n,x in enumerate(xs)]
    def beam(s,o,C):
        """보. 짧은 기둥은 보와 한 조각이다. 밑이 막힌 닿자에는 목처럼 붙고, 열린 닿자에는 틈 하나를 두고 들어간다"""
        l,t,hv,vv,th=o['l'],o['t'],o['hv'],o['vv'],o['th']; x0,x1,b0,b1=o['hx0'],o['hx1'],o['b0'],o['b1']; S=s.slit; j=last(l); s.bx=(x0,b0,x1,b1); s.E=s.Eb; up=[]; dn=[]
        for n,(x,tv,f) in enumerate(o['posts'] if not(t=='ㅅ' and hv=='ㅜ' and not vv) else []):
            a,c=x-tv/2,x+tv/2; z=tv*s.pm('z%d'%n,.03,.06)
            if hv in 'ㅗㅛ':
                if s.sunk: pass      # ㅆㅉ의 가운데 발이 내려와 있다
                elif l=='ㄲ' or (two:=hv=='ㅛ') and j in 'ㅅㅈㅊ': y=C[1]-S-abs(z); up.append([(c+f,b1),(c-f,y+z),(a+f,y-z),(a-f,b1)])
                elif j in 'ㄱㅋ': y=s.reach(o,C,a,tv)-abs(z)*.7; up.append([(c+f,b1),(c-f,y+z),(a+f,y-z),(a-f,b1)])
                elif j in FLAT: y=C[1]+(min(th*.42,36) if j in 'ㅇㅎ' else 14); up.append([(c+f,b1),(c-f,y),(a+f,y),(a-f,b1)])
                else: up.append(s.roof(tv,b1,th))
            else:
                y=s.drop(o,a,tv) if t else o['u0']; f=math.copysign(min(abs(f),(b0-y)*.17),f); e=abs(z)*(1 if not t else 2 if s.free else 0); e=min(e,(b0-y)*.24); g=(lambda x:s.Ep[4](x)-s.E[2](x)) if t else FLATS      # 받침 윗선을 따라간다
                dn.append([(a-f,b0),(a+f,y+g(a)+(e if z>0 else 0)),(c-f,y+g(c)+(0 if z>0 else e)),(c+f,b0)])
        q=[(x0,b0)]+[p for d in dn for p in d]+[(x1,b0),(x1,b1)]+[p for d in up[::-1] for p in d]+[(x0,b1)]
        return [s.piece(q,k='H')]
    def reach(s,o,C,x,tv):
        """ㄱㅋ 속으로 올라가는 기둥 끝. 위 가로획과도 틈 하나를 둔다"""
        S=s.slit; th=o['th']; h=C[3]-C[1]; b1=o['b1']
        if last(o['l'])=='ㄱ': ceil=C[3]-min(th,h*.62)*1.08
        else: t=min(th,(h-s.vee-1.75*S)*.5); g=max(s.vee,min(t*.7,(h-2*t)*.42)); ceil=C[3]-2*t-g*.95
        room=ceil-b1; return b1+max(min(room*s.rise,room-S*1.35),min(S*1.7,room-S*1.3))
    def unwp(s,a):
        """기울이고 나면 a에 놓일 점"""
        p=a
        for _ in range(5): r=s.wp([p])[0]; p=(p[0]+a[0]-r[0],p[1]+a[1]-r[1])
        return p
    def roof(s,tv,b1,th):
        """ㅅㅈㅊ 밑의 짧은 기둥: 가랑이와 나란히, 틈 하나를 두고 자른 지붕"""
        (xl,yl),(xc,yc),(xr,yr)=s.crotch; S=s.slit*(1.36 if s.layer else 1); m1=(yc-yl)/max(1,xc-xl); m2=(yc-yr)/max(1,xr-xc); r1,r2=S*math.hypot(1,m1),S*math.hypot(1,m2); L=lambda x:yl+(x-xl)*m1-r1; R=lambda x:yr+(xr-x)*m2-r2; Y=lambda x:b1+s.E[3](x)
        ap=(yr+xr*m2-r2-yl+xl*m1+r1)/(m1+m2); y=L(ap); lo=max(th*.7,S*2); a,c=xc-tv/2,xc+tv/2; q=[]
        if y-Y(ap)<S*.5: return []
        if R(c)-Y(c)>lo: q=[(c,Y(c)),(c,R(c))]
        else:
            x=ap
            for _ in range(5): x=ap+(y-Y(x))/m2
            q=[(x,Y(x))]
        q.append((ap,y))
        if L(a)-Y(a)>lo: q+=[(a,L(a)),(a,Y(a))]
        else:
            x=ap
            for _ in range(5): x=ap-(y-Y(x))/m1
            q.append((x,Y(x)))
        return [s.unwp(p) for p in q]
    def drop(s,o,x,tv):
        """ㅜ 기둥이 내려갈 자리: 받침에 닿는다. 위가 열린 받침(ㄴㅂ)에는 틈을 두고 들어가고, 꼭지가 있는 받침(ㅊㅎ)에는 닿지 않는다"""
        t=o['t']; f1,f0,th,S=o['f1'],o['f0'],o['tt'],s.slit; s.free=True
        if o['under']: return f1+S
        j=t if t not in DBL else DBL[t][0] if x+tv/2<(o['fx0']+o['fx1'])/2 else DBL[t][1]
        if j in 'ㅅㅊㅎ' or t in DBL: return f1+S
        if j=='ㄴ': return f1+S if x<o['fx0']+o['tf']*1.05+S*.8 else max(f1-(f1-f0-th)*.45,f0+th+S)      # ㅠ의 왼 기둥은 ㄴ의 기둥 위에서 틈 하나를 두고 멎는다
        if j=='ㅂ': return f1+S*(.15 if o['hv']=='ㅜ' and not o['vv'] else 1)
        s.free=False; return f1-(22 if j!='ㅇ' else min(th*.42,36))
    def flag(s,x,xe,q,ha,k,side):
        """곁줄기: 기둥에서 조금 좁게 나와 끝에서 벌어진다. 반시계(오른쪽이면 아래에서 위로)"""
        a=ha*s.u(k+'a',.40,.46); c=ha*s.u(k+'c',.40,.46); d=ha*s.u(k+'d',.47,.55); e=ha*s.u(k+'e',.47,.55); m=q+ha*s.pm(k+'m',.02,.07); z=abs(xe-x)*s.pm(k+'z',.02,.07)
        return [(x,q-a),(xe+z,m-d),(xe-z,m+e),(x,q+c)] if side=='r' else [(x,q+c),(xe-z,m+e),(xe+z,m-d),(x,q-a)]
    def armh(s,o): h=min(o['th']*.94,s.th*.9); return h if not o['under'] else max(h*.78,min(o['th']*.9,86)) if o['t'] else h*.78
    def window(s,o):
        r=Han.window(s,o); j=last(o['l']); S=s.slit
        if j=='ㄴ': h=o['c1']-o['c0']; t=min(o['th'],h*.66); return o['c0']+t*1.08+min(t*.36,(h-t)*.16)*(.34 if o['t'] else .83)+S*1.05,o['c1']-S*1.6      # 들린 팔 위로
        if j=='ㅅ': return r[0],o['c1']-S*1.6
        return r
    def armpos(s,o,C,y0,y1):
        """곁줄기의 높이. 기둥 끝에 너무 붙어 턱처럼 보이지 않게 띄우고, 둘이면 사이를 지킨다"""
        S=s.slit; vv=o['vv']; ha=s.armh(o); m=(y0+y1)/2; h=y1-y0; two=vv in 'ㅑㅒㅕㅖ'; mc=(C[1]+C[3])/2; a,b=y0+S*1.5,y1-S*1.5
        if o['under']: o['ha']=ha; return [o['b0']-max(S*1.25,40)-ha*.53]
        if o['hv']: m=mc if not o['t'] else mc*.55+m*.45
        elif vv in 'ㅓㅕㅔㅖ': m=m*.45+mc*.55+(h*(.125 if not two else .07) if last(o['l']) in 'ㅅㅈㅊ' else 0)      # ㅅㅈㅊ의 어깨 쪽이 비어 있어 곁줄기를 올리면 길게 나온다
        if o['into'] and o['win']: a,b=max(a,o['win'][0]),min(b,o['win'][1])
        gap=max(S*1.7,ha*.38); ha=min(ha,(b-a-gap)/2 if two else b-a); d=max(h*.135,(ha+gap)/2) if two else 0; d=min(d,(b-a-ha)/2); o['ha']=ha; m=min(max(m,a+ha/2+d),b-ha/2-d)
        return [m+d,m-d] if two else [m]
    def rim(s,y):
        """높이 y에서 첫닿자의 오른쪽 끝"""
        m=None
        for q in s.Cq:
            for a,b in zip(q,q[1:]+q[:1]):
                if (a[1]>y)!=(b[1]>y): x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]); m=x if m is None or x>m else m
        return m
    def nook(s,x,q,ha,amax,k):
        """ㅓ의 곁줄기. 끝을 닿자의 윤곽과 나란히, 틈 하나를 두고 자른다"""
        S=s.slit*1.02; a,c,d,e=[ha*s.u(k+n,.42,.47) for n in 'ac']+[ha*s.u(k+n,.46,.52) for n in 'de']; lo,hi=q-d,q+e; r0,r1=s.rim(lo),s.rim(hi); g=0
        if r0 is not None and r1 is not None: g=max(-.22,min(.22,(r1-r0)/(hi-lo)))
        g=g or s.pm(k+'g',.03,.07); P=-1e9
        for y in [lo+(hi-lo)*i/10 for i in range(-3,14)]+[p[1]+z for f in s.Cq for p in f if lo-S<p[1]<hi+S for z in(-.5,.5)]:
            r=s.rim(y)
            if r is None: continue
            o=max(0,lo-y,y-hi)
            if o<S*.97: P=max(P,r+math.sqrt(S*S-o*o)*math.hypot(1,g)-g*(min(hi,max(lo,y))-q))
        P=max(P,x-amax); return [(x,q+c),(P+g*e,hi),(P-g*d,lo),(x,q-a)]
    def stem(s,o,C):
        vv,tv,th=o['vv'],o['tv'],o['th']; t=o['t']; s1,s2,xe,arm=o['s1'],o['s2'],o['xe'],o['arm']; S=s.slit; y0=s.Y0 if not t else o['f1']+S; y1=s.Y0+s.H; P1,P2,Q1,Q2,B,T=s.Ep; Q=sorted(s.armpos(o,C,y0,y1)) if vv!='ㅣ' else []; ha=o.get('ha',0)
        def edge(x,f,ya,yb,twigs=()):
            """기둥의 한쪽 변을 ya에서 yb로. 꺾인 자리와 곁줄기를 함께 지난다"""
            o=[]; at=ya
            for r in twigs: o+=[(x+f(t),t) for t in f.mid(at,r[0][1],30)]+[(x+f(r[0][1]),r[0][1]),r[1],r[2],(x+f(r[3][1]),r[3][1])]; at=r[3][1]
            return o+[(x+f(t),t) for t in f.mid(at,yb,30)]
        def pil(xa,fa,xb,fb,L=(),R=()):
            """기둥 하나: 왼쪽 선 fa, 오른쪽 선 fb. L과 R은 옆에 달린 곁줄기"""
            return paper([(xa+fa(y0),y0+B(xa)),*[(t,y0+B(t)) for t in B.mid(xa,xb)],(xb+fb(y0),y0+B(xb)),*edge(xb,fb,y0,y1,R),(xb+fb(y1),y1+T(xb)),*[(t,y1+T(t)) for t in T.mid(xb,xa)],(xa+fa(y1),y1+T(xa)),*edge(xa,fa,y1,y0,L[::-1])])
        def sill(x,f,xb,fb,q):
            """ㅝㅞ에 받침이 올 때의 ㅓ: 받침 위를 지나는 가위질 한 번이 기둥과 곁줄기의 밑변을 함께 자른다"""
            a=o['amax']; hi=q+ha*s.u('a0e',.47,.53); xl=x-a; z=a*s.pm('a0g',.03,.08)
            return paper([(xl-z,y0+B(xl)),*[(t,y0+B(t)) for t in B.mid(xl,xb)],(xb+fb(y0),y0+B(xb)),*edge(xb,fb,y0,y1),(xb+fb(y1),y1+T(xb)),*[(t,y1+T(t)) for t in T.mid(xb,x)],(x+f(y1),y1+T(x)),*edge(x,f,y1,hi+4),(x+f(hi),hi+ha*s.pm('a0c',.02,.06)),(xl+z,hi)])
        if vv=='ㅣ': return [pil(s2,P1,s2+tv,P2)]
        if o['under'] and t: r=sill(s1,P1,s1+tv,Q1 if o['two'] else P2,Q[0]); return [r,pil(s2,Q1,s2+tv,Q2)] if o['two'] else [r]
        if vv in 'ㅏㅑ': return [pil(s2,P1,s2+tv,P2,R=[s.flag(s2+tv,xe,q,ha,'a%d'%n,'r') for n,q in enumerate(Q)])]
        if vv in 'ㅓㅕ': return [pil(s2,P1,s2+tv,P2,L=[s.nook(s2,q,ha,o['amax'],'a%d'%n) for n,q in enumerate(Q)])]
        if vv in 'ㅔㅖ': return [pil(s1,P1,s1+tv,Q1,L=[s.nook(s1,q,ha,o['amax'],'a%d'%n) for n,q in enumerate(Q)]),pil(s2,Q1,s2+tv,Q2)]
        # ㅐㅒ: 한 덩어리에 위아래에서 가위집을 낸다
        a,b=s1+tv,s2; g=b-a; c=(a+b)/2; e1,e2=g*s.pm('r1',.1,.3),g*s.pm('r2',.1,.3); lo,hi=Q[0]-ha*.5,Q[-1]+ha*.5; f=.62
        q=[(s1+P1(y0),y0+B(s1)),(c-g*f+Q1(y0),y0+B(c)),(c+e1-g*.16,lo),(c+e1+g*.2,lo+g*.06),(c+g*f+Q1(y0),y0+B(c)),(s2+tv+Q2(y0),y0+B(s2+tv)),*[(s2+tv+Q2(t),t) for t in Q2.mid(y0,y1)],(s2+tv+Q2(y1),y1+T(s2+tv)),(c+g*f+Q1(y1),y1+T(c)),(c+e2+g*.18,hi),(c+e2-g*.2,hi-g*.05),(c-g*f+Q1(y1),y1+T(c)),(s1+P1(y1),y1+T(s1)),*[(s1+P1(t),t) for t in P1.mid(y1,y0)]]
        h=[[(c-g*.36,Q[0]+ha*.5),(c+g*.42,Q[0]+ha*.47),(c+g*.4,Q[1]-ha*.5),(c-g*.42,Q[1]-ha*.46)]] if len(Q)==2 else []
        return [paper(q,*h)]
    # ───── 층과 너비
    def _stack(s,l,hv,t,ty,th,c,under,open_l,T=None,vv=''):
        S=s.slit; H=s.H; m=min; e=last(l); G=e in 'ㄱㅋ'; flat=e in FLAT or l in 'ㅆㅉ'
        low=lambda j:3.6 if hv and t and j in 'ㄹㅌ' else mx(LOWS,j); wh=lambda T,j,k:max(mx(T,j)*c*k,low(j)*S*(s.air if j not in 'ㄱㄴㅅㅈㅊ' else 1),mx(HOLE,j)*s.gr*th)
        r={'bt':(1.16 if under and t else 1)*th if hv else 0,'l':INK_(l)*th+wh(WI,l,{'RT':1.28,'MT':1.06}.get(ty,1.04 if t else 1)),'t':0,'stub':0,'g':0,'g2':0}
        if t: r['t']=T or INK_(t)*th*(.92 if t in 'ㅅㅈㅊ' else 1)+wh(WF,t,1); r['g2']=S
        if hv and hv in 'ㅗㅛ':
            if l=='ㄲ': r['stub']=S+max((s.kk if S>s.TIGHT else .55)*th*.7,S)
            elif G: r['stub']=S*((2.7 if e=='ㄱ' else 2.3) if t else 2.2 if e=='ㅋ' else 1.6)+(m(.1*c,.03*H) if t else m(.16*c,.05*H))
            elif hv=='ㅛ' and l in 'ㅆㅉ': r['stub']=S+max(.6*th,1.6*S)
            elif flat: r['stub']=max((2.55 if hv=='ㅗ' else 2.1)*S,m(.34*c,.1*H)) if t else max((2.9 if hv=='ㅛ' else 2.4)*S,m(.42*c,.17*H))
            else: r['stub']=S+(max(.55*th,S) if hv=='ㅛ' else 0)
        elif hv and hv in 'ㅜㅠ':
            r['g']=S
            if under: r['stub']=th*.86+S*2.5 if not t else max(th*.78,min(th*.9,86))+S*1.3
            else: r['stub']=max((2.9 if t not in 'ㅇㅎ' else 2)*S,m(.36*c,s.UT*H)) if t else max(.7*th,4.2*S,m(.7*c,(s.UL if l!='ㅅ' else .175)*H))
            if t: r['g2']=S if under else 0
            if t=='ㅅ' and hv=='ㅜ' and not vv: r['stub']=1.3*S
            elif t and not under and (first(t) in 'ㅅㅊㅎㅂ' or t in DBL): r['stub']=max(r['stub'],S+max(.48*th,1.65*S))
        elif hv: r['g']=S+(m(.1*c,.03*H) if G else 0)
        r['sum']=r['l']+r['t']+r['stub']+r['g']+r['g2']+r['bt']; return r
    def _cols(s,o,f):
        W=s.W; l,t,vv,hv,th,ty=o['l'],o['t'],o['vv'],o['hv'],o['th'],o['ty']; X0=s.X0; S=s.slit; j=last(l); cap=min(s.tv*f,th*s.vh); o['cap']=cap; o['into']=0
        if vv:
            two=vv in 'ㅐㅒㅔㅖ'; right=vv in 'ㅏㅑ'; inn=vv in 'ㅓㅕㅔㅖ'
            for k in range(60):
                sc=1-k*.012; tv=min(min(s.tv*f,max(cap,s.tv*f*.8))*(.9 if two else 1),POST.get(l,(200,999))[0 if two else 1] if not hv else 999)*sc
                win=s.window(o) if inn and not hv else None; n2=vv in 'ㅕㅖ'; ha=min(th*.94,s.th*.9); fit=win and win[1]-win[0]>=(ha*1.06 if not n2 else ha*2.5)
                deep={'ㄴ':1,'ㅅ':.92,'ㅈ':.92,'ㅊ':.92,'ㄷ':.9,'ㅍ':.7}.get(j,0) if fit else .62 if j=='ㅌ' and inn and not hv and not n2 else 0
                arm=s.arm*W if right else s.arm*W*(.98 if deep else .86) if inn else 0
                br=max(S*2,.07*W)*s.air if vv in 'ㅐㅒ' else S
                s2=W-tv-(arm if right else 0); s1=s2-br-tv if two else s2
                lim=s1-S-(arm*(1-deep) if inn and not o['under'] else 0)+(W*.022 if inn and not hv and j in 'ㄱㅋ' else 0); w=lim; tc=min(cap*1.0,tv,w/(s.vi(l)+VHO(l)*s.grx*1.35))
                if tc>=s.thin*tv: break
            if hv in ('ㅗ','ㅛ') and j in 'ㄱㅋ' and l not in DBL: tc=min(tc,w*.36)
            o.update(tv=tv,s1=X0+s1,s2=X0+s2,arm=arm,two=two,xe=X0+W,win=win if fit and deep else None,into=deep,amax=arm*({'ㄴ':2.5,'ㄷ':1.7,'ㅅ':2.3,'ㅈ':2.3,'ㅊ':2,'ㅍ':1.6}.get(j,1.3) if not hv else 1.05),cx0=X0,cx1=X0+lim,tc=tc,hx0=X0,hx1=X0+s1-S)
        else:
            i={'ㅅ':.012,'ㅈ':.012,'ㅊ':.012,'ㅎ':.02,'ㅍ':.02}.get(j,.03)*W; w=W-2*i; tc=min(cap,w/(s.vi(l)+VHO(l)*s.grx)); o.update(tv=cap,cx0=X0+i,cx1=X0+W-i,tc=tc,hx0=X0,hx1=X0+W,xe=X0+W-i)
        if t:
            i={'ㅅ':.012,'ㅈ':.012,'ㅊ':.012,'ㅎ':.02}.get(t,.03 if t not in DBL else .015)*W; x0=X0+i; x1=X0+W-i
            if vv and vv in 'ㅏㅑ': x1=o['s2']+o['tv']+o['arm']*.45
            w=x1-x0; o.update(fx0=x0,fx1=x1,tf=min(cap,o['tt']*s.vh*1.1,o['tv'],w/(s.vi(t)+VHO(t)*s.grx)))
    # ───── 가위질: 한 글자의 모든 조각이 나눠 갖는 선
    def lines(s,o):
        th,tv,S=o['th'],o['tv'],s.slit; W,H=s.W,s.H; xm,ym=s.X0+W/2,s.Y0+H/2; hv,vv,t=o['hv'],o['vv'],o['t']; q=lambda *a,**k:s.tilt(*a,**k)
        b=s.bend; T=b('T',xm,q('T',.75,th*.08,W/2),W/2); B=b('B',xm,q('B',.75,th*.08,W/2),W/2); h1=q('H1',1.7,th*.12,W/2); h2=q('H2',1.7,th*.12,W/2,sign=(-1 if h1>0 else 1) if s.u('H2s')<.75 else 0); H1,H2=b('H1',xm,h1,W/2),b('H2',xm,h2,W/2)
        ph=(H if not t else s.Y0+H-o['f1'])/2; py=s.Y0+H-ph; thin=min(tv,o['tc'])
        lean=vv and last(o['l']) in 'ㄱㅋ' and not hv; p1=q('P1',3 if lean else 2.3,thin*(.14 if lean else .1),ph,sign=1 if lean else 0); P1=b('P1',py,p1,ph); P2=b('P2',py,q('P2',1.7,tv*.08,ph,sign=-1 if p1>0 else 1),ph); Q1=b('Q1',py,q('Q1',1.8,tv*.09,ph),ph); Q2=b('Q2',py,q('Q2',1.7,tv*.08,ph),ph); V1=P1 if not(vv and vv in 'ㅓㅕㅔㅖ' and not o['under']) or o['into']>.6 else b('V1',py,q('V1',2,thin*.09,ph),ph)
        LE=b('LE',ym,q('LE',1.8,o['tc']*.1,H/2),H/2 if not hv and not t else ph*.5); RE=ln(ym,q('RE',1.8,o['tc']*.1,H/2)); bot=H2 if t else B
        s.Ep=P1,P2,Q1,Q2,bot,T; low=B if not hv and not t else H2 if not hv else H1
        s.Ec=LE,V1 if vv else RE,low,T
        hb=H2 if t and hv not in 'ㅜㅠ' else B if hv and hv not in 'ㅜㅠ' else b('H3',xm,q('H3',1.5,th*.1,W/2,sign=(1 if h2>0 else -1) if t else 0),W/2); bh=(o['b0']+o['b1'])/2 if hv else 0
        s.Eb=ln(bh,q('BL',5,th*.12,th/2)),P1 if vv else ln(bh,q('BR',5,th*.12,th/2)),hb,H1
        if t: fh=(o['f0']+o['f1'])/2; hh=(o['f1']-o['f0'])/2; tf=o['tf']; s.Et=ln(fh,q('FL',3,tf*.08,hh)),ln(fh,q('FR',3,tf*.08,hh)),B,H2
    def draw(s,o):
        ch=chr(0xAC00+(CHO.index(o['l'])*21+JUNG.index(o['v']))*28+JONG.index(o['t'])); s.key=ch+str(SEED.get(ch+s.salt,'')); s.free=True; s.two=bool(o['vv']) and o['vv'] in 'ㅐㅒㅔㅖ'; s.layer=bool(o['hv'] and o['t']); s.lines(o); th=o['th']; C=(o['cx0'],o['c0'],o['cx1'],o['c1'])
        l,t,hv=o['l'],o['t'],o['hv']; P=o['posts']=s.posts(o,C); ends=(P[0][0]-(P[0][1]/2-P[0][2])*.9,P[-1][0]+(P[-1][1]/2-P[-1][2])*.9) if P else None
        s.sole=ends if hv in ('ㅗ','ㅛ') and last(l) in 'ㅇㅎ' else None; s.crown=None; s.host=hv=='ㅗ' and last(l) in 'ㅅㅈㅊ' and l not in DBL; s.sunk=C[1]-o['b1']+th*.3 if hv=='ㅗ' and l in 'ㅆㅉ' else 0; sunk=s.sunk; s.flat_r=o['vv'] in tuple('ㅓㅕㅔㅖ') and not o['under']; s.back=o['into']*o['arm'] if last(l)=='ㅌ' and o['into'] else 0; s.pair=hv=='ㅛ'; s.vast=hv=='ㅡ' and bool(t) and last(l) in 'ㅅㅈㅊ' and l not in DBL;      # 즉의 가랑이를 넓게 파서 지붕이 든 족과 갈리게 한다
        s.lone=hv in ('ㅜ','ㅠ','ㅡ') and not t and not o['vv']
        s.bx,s.E=C,s.Ec; out=s.jamo(o['l'],C,o['tc'],th,o['ty']); s.sole=None; s.sunk=0; s.Cq=[flatten(c) for p in out for c in p.contours]; s.host=s.flat_r=s.pair=s.lone=s.vast=False; s.back=0
        if o['hv']: s.sunk=sunk; out+=s.beam(o,C); s.sunk=0
        if o['vv']: out+=s.stem(o,C)
        if o['t']: s.bx,s.E=(o['fx0'],o['f0'],o['fx1'],o['f1']),s.Et; key=s.key; s.key+='T'; s.neck=o['b0']-o['f1']+16 if hv=='ㅜ' and t=='ㅅ' and not o['vv'] else 0; s.crown=ends if hv in ('ㅜ','ㅠ') and t=='ㅇ' and not o['under'] or s.neck else None; out+=s.jamo(o['t'],s.bx,o['tf'],o['tt'],'T'); s.key=key; s.crown=None; s.neck=0
        return s.union(out)
    def alone(s,j,f=1):
        s.key=j; s.Cq=[]; s.free=True; s.two=s.layer=False; s.sole=s.crown=None; s.sunk=0; s.host=s.flat_r=False; mx_=s.X0+s.W/2; my=s.Y0+s.H/2
        if j not in JUNG:
            w=s.W*(.94 if j not in DBL else .97); h=s.H*(.85 if j not in 'ㅊㅎ' else .92); tv=min(s.tv*f,w/(s.vi(j)+VHO(j)*s.grx)); th=min(s.th*f,(h-mx(LOWS,j)*s.slit)/INK_(j)); b=(mx_-w/2,my-h/2,mx_+w/2,my+h/2); q=s.tilt
            s.bx=b; s.E=ln(my,q('LE',2,tv*.1,h/2)),ln(my,q('RE',2,tv*.1,h/2)),ln(mx_,q('B',1,th*.08,w/2)),ln(mx_,q('T',1,th*.08,w/2)); s.wisp=60; s.keen=True; p=s.union(s.jamo(j,b,tv,th,'A')); s.keen=False; del s.wisp; return settle(p)      # 줄여 쓰는 옛 겹낱자에서 골이 더 가늘어지므로 문턱을 낮춘다
        o=s.plan('ㅇ',j,'',f*1.2); s.lines(o)
        if not o['vv'] and o['hv'] in 'ㅗㅛ': o['c0']=o['b1']+s.H*min(.3,s.UL+.03)
        if not o['vv'] and o['hv'] in 'ㅜㅠ': o['u0']=o['b0']-s.H*(s.UL+.05)
        C=(o['cx0'],o['c0'],o['cx1'],o['c1']); o['posts']=s.posts(o,C); p=s.union((s.beam(o,C) if o['hv'] else [])+(s.stem(o,C) if o['vv'] else [])); b=p.bounds
        return settle(p.transform(1,0,0,1,mx_-(b[0]+b[2])/2,my-(b[1]+b[3])/2 if not o['vv'] else 0))
# ───── 로마자, 숫자, 부호. 한글과 같은 가위로 오린다: 곧은 글자는 ㄷㄹㅁ처럼 가윗밥과 쐐기 구멍, 둥근 글자는 ㅇ처럼 여러모꼴에 잎 구멍
ASC_,DES_=772,-186      # 소문자의 올려긋기와 내려긋기
class Box:
    """글자 하나를 오릴 종이: 너비 w, 아래 y0, 위 y1, 세로획 V, 가로획 T"""
    def __init__(s,H,ch,w,y0,y1,V,T): s.H,s.ch,s.w,s.y0,s.y1,s.V,s.T,s.h=H,ch,w,y0,y1,V,T,y1-y0; s.n=0
    def u(s,k,a=0,b=1): return s.H.u(k,a,b)
    def pm(s,k,a,b): return s.H.pm(k,a,b)
    def bite(s,lo,hi,d,L,kind='V',at=None):
        """가윗밥의 끝. V는 한 점, W는 비스듬한 두 점. (안쪽 자리, 옆을 따라 잰 자리)"""
        s.n+=1; k='b%d'%s.n; g=hi-lo
        if kind=='V': return [(d,lo+g*(s.u(k,.34,.66) if at is None else at))]
        w=g*s.u(k+'w',.5,.62); m=(lo+hi)/2+(g*s.pm(k+'m',.02,.06) if at is None else g*(at-.5)); e=min(abs(L)*.1,22); z=s.pm(k+'a',.4,1)*e*.5; return [(d+z,m-w/2),(d-z,m+w/2)]
    def r(s,lo,hi,d,kind='V',x=None,x2=None,at=None):
        """오른쪽에서 잘라 들어간다(아래에서 위로)"""
        x=s.w if x is None else x; return [(x,lo),*s.bite(lo,hi,d,x-d,kind,at),(x if x2 is None else x2,hi)]
    def l(s,lo,hi,d,kind='V',x=0,x2=None,at=None):
        """왼쪽에서 잘라 들어간다(위에서 아래로)"""
        return [(x if x2 is None else x2,hi),*s.bite(lo,hi,d,d-x,kind,at)[::-1],(x,lo)]
    def b(s,lo,hi,d,kind='V',y=None,at=None):
        """밑에서 잘라 들어간다(왼쪽에서 오른쪽으로)"""
        y=s.y0 if y is None else y; return [(lo,y),*[(q,p) for p,q in s.bite(lo,hi,d,d-y,kind,at)],(hi,y)]
    def t(s,lo,hi,d,kind='V',y=None,at=None):
        """위에서 잘라 들어간다(오른쪽에서 왼쪽으로)"""
        y=s.y1 if y is None else y; return [(hi,y),*[(q,p) for p,q in s.bite(lo,hi,d,y-d,kind,at)][::-1],(lo,y)]
    def slot(s,x0,y0,x1,y1): s.n+=1; return s.H.slot('s%d'%s.n,x0,y0,x1,y1)
    def leaf(s,cx,cy,l,g,deg): s.n+=1; return s.H.leaf('f%d'%s.n,cx,cy,l,g,deg+s.pm('fd%d'%s.n,2,6))
    def ring(s,x0,y0,x1,y1,bl=(.29,.24),br=(.29,.24),tr=(.29,.24),tl=(.29,.24)):
        """귀를 잘라 낸 네모. 귀마다 (가로 몫, 세로 몫)이고 셋째 값이 있으면 두 번에 나누어 잘라 둥글린다. 왼쪽 아래부터 반시계"""
        w,h=x1-x0,y1-y0; o=[]
        for c,(X,Y,sx,sy) in zip((bl,br,tr,tl),((x0,y0,1,1),(x1,y0,-1,1),(x1,y1,-1,-1),(x0,y1,1,-1))):
            if not c: o.append((X,Y)); continue
            s.n+=1; k='c%d'%s.n; a=(X+sx*w*c[0]*s.u(k+'x',.88,1.12),Y); b=(X,Y+sy*h*c[1]*s.u(k+'y',.88,1.12)); q=[b,a] if sx*sy>0 else [a,b]
            if len(c)>2: m=lerp(*q,s.u(k+'m',.42,.58)); u=unit(sub(q[1],q[0])); e=min(w,h)*c[2]; q=[q[0],(m[0]+u[1]*e,m[1]-u[0]*e),q[1]]
            o+=q
        return o
def latin(H):
    S=H.slit; G={}; C=CAP; X=XH; A=ASC_; D=DES_; V,T=216,170; v,t=200,148; O=9
    def put(ch,w,f,y0=0,y1=C,V=V,T=T,dl=0,dr=0,seed=''):
        """f(b)가 돌려준 조각들 [(겉, 구멍...)]을 기울여 한 글자로"""
        H.key='로마자'+ch+seed; H.air=1; H.ringed=False; H.free=True; b=Box(H,ch,w,y0,y1,V,T); hw,hh=w/2,(y1-y0)/2; q=H.tilt; H.bx=(0,y0,w,y1)
        H.E=H.bend('LE',y0+hh,q('LE',1.6,V*.075,hh),hh),H.bend('RE',y0+hh,q('RE',1.6,V*.075,hh),hh),H.bend('B',hw,q('B',.9,T*.07,hw),hw),H.bend('T',hw,q('T',.9,T*.07,hw),hw)
        G[ch]=(settle(H.union([H.piece(c[0],*c[1:],k='p%d'%i) for i,c in enumerate(f(b))])),dl,dr)
    low=lambda ch,w,f,y0=0,y1=X,**k:put(ch,w,f,y0,y1,**{**dict(V=v,T=t),**k})
    # ── 대문자
    def f(b):
        w,h,V,T=b.w,b.h,b.V*.95,b.T; a=V*.7; k=(w/2-a)/h; y=T*.96; z=y+T*.74; X0=lambda y:V+k*y
        return [([(0,0),(V,0),(X0(y),y-5),(w-X0(y),y+5),(w-V,0),(w,0),(w/2+a,h),(w/2-a,h)],[(X0(z)-4,z),(w-X0(z)+4,z-6),(w/2+6,h-T*1.32)])]
    put('A',660,f,V=234)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; x=w*.945; g=h-2.6*T; a=T*.92; m=a+g*.53; n=m+T*.82; y=(m+n)/2
        return [([(0,0),(w-85,0),(w,92),(w-2,y-60),(w-92,y+4),(x,y+62),(x-4,h-84),(x-88,h),(0,h)],b.slot(V,a,w-V*.95,m),b.slot(V,n,x-V*.95,h-T*.86))]
    put('B',610,f,V=204)
    def f(b):
        w,h=b.w,b.h; q=b.ring(0,b.y0,w,b.y1,(.27,.23,.05),(.25,.2),(.24,.2),(.28,.23,.05)); m=b.y0+h*.5; g=h*.255; i=[k for k,p in enumerate(q) if p[0]==w]; k=i[0]+1
        return [(q[:k]+b.r(m-g/2,m+g/2,b.V,'W',x=w-4,x2=w-14)+[(w-12,q[k][1])]+q[k+1:],)]
    put('C',620,f,-O,C+O)
    put('D',622,lambda b:[(b.ring(0,0,b.w,b.h,None,(.3,.25,.04),(.29,.25,.04),None),b.slot(b.V*1.08,b.T*1.1,b.w-b.V*1.12,b.h-b.T*1.1))])
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; g=(h-3*T)*.72; t=(h-2*g)/3
        return [([(0,0),(w,0),*b.r(t,t+g,V,x=w-8,x2=w-30),*b.r(t*2+g,t*2+2*g,V,x=w-34,x2=w-12),(w-4,h),(0,h)],)]
    put('E',530,f)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y=h*.31; z=y+T*.93
        return [([(0,0),(V*1.02,0),(V*.97,y-4),(w*.87,y+6),*b.r(z,h-T*.98,V,x=w*.86,x2=w-10),(w,h),(0,h)],)]
    put('F',505,f)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y0,y1=b.y0,b.y1; q=b.ring(0,y0,w,y1,(.26,.22,.05),(.2,.15),(.23,.19),(.28,.23,.05)); m=y0+h*.52; g=h*.165; i=[k for k,p in enumerate(q) if p[0]==w]; k=i[0]+1
        return [(q[:k]+[(w-2,m),(w*.51,m+8),(w*.475,y0+T*1.0),(V*1.02,y0+T*1.52),(V*.97,m+g*.66),(w-16,m+g*1.06),(w-14,q[k][1])]+q[k+1:],)]
    put('G',660,f,-O,C+O,V=212)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y=h*.5
        return [([(0,0),*b.b(V,w-V,y-T*.46,'W'),(w,0),(w,h),*b.t(V,w-V,y+T*.46,'W'),(0,h)],)]
    put('H',660,f)
    put('I',232,lambda b:[([(0,0),(b.w,0),(b.w,b.h),(0,b.h)],)])
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; q=b.ring(0,b.y0,w,h,(.24,.17),(.22,.16),None,None)
        return [(q[:4]+[(w,h),(w-V*1.02,h),(w-V*.97,T*1.22),(V*.86,T*1.02),(V*.9,h*.40),(0,h*.385)],)]
    put('J',496,f,-O,C,V=226,T=186)
    def f(b):
        w,h,V=b.w,b.h,b.V
        return [([(0,0),(V,0),(V*1.02,h*.285),(w-V*1.36,0),(w,0),(w*.655,h*.515),(w-14,h),(w-V*1.36,h),(V*.98,h*.68),(V*1.01,h),(0,h)],)]
    put('K',680,f)
    put('L',466,lambda b:[([(0,0),(b.w,0),(b.w-8,b.T*1.06),(b.V*.96,b.T*.94),(b.V*1.03,b.h),(6,b.h)],)],V=236,T=204)
    def f(b):
        w,h,V=b.w,b.h,b.V*.93; c=w/2; m=74
        return [([(0,0),*b.b(V,c-m,h*.56,at=.42),*b.b(c+m,w-V,h*.55,at=.56),(w,0),(w-14,h),*b.t(c-112,c+112,h*.47),(12,h)],)]
    put('M',850,f)
    def f(b):
        w,h,V=b.w,b.h,b.V*.96; z=w*.265
        return [([(0,0),(V,0),(V*1.01,h*.63),(V+z,0),(w,0),(w,h),(w-V,h),(w-V*1.01,h*.37),(w-V-z,h),(0,h)],)]
    put('N',690,f)
    eye=lambda cx,cy,l,g,dx=0,e=0:[(cx-dx,cy-l/2),(cx+g/2,cy-l*e),(cx+dx,cy+l/2),(cx-g/2,cy+l*e)]      # 곧추선 잎. 기울면 빗금 그은 글자로 읽힌다
    round_=lambda b,g,l,d,c=.05,up=0:[(b.ring(0,b.y0,b.w,b.y1,(.29,.25,c),(.28,.26),(.29,.25,c),(.28,.24)),b.leaf(b.w*(.5+b.pm('hx',.005,.02)),(b.y0+b.y1)/2+up,l,g,d))]
    oh=lambda b,l,g,dx,e,c=.05:[(b.ring(0,b.y0,b.w,b.y1,(.29,.25,c),(.28,.26),(.29,.25,c),(.28,.24)),eye(b.w*.497,(b.y0+b.y1)/2,l,g,dx,e))]
    put('O',712,lambda b:oh(b,430,170,9,.07),-O,C+O,V=210)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y=h*.285; q=b.ring(V,y,w,h,None,(.24,.2),(.24,.19),None)
        return [([(0,0),(V*1.02,0),(V*.97,y-4)]+q[1:-1]+[(0,h)],b.slot(V,y+T*.93,w-V*.96,h-T*.95))]
    put('P',590,f)
    def f(b):
        w=b.w; q=(round_(b,146,330,97)[0][0],eye(w*.46,442,322,166,-8,.05)); k=[(w*.73,-112),(w*1.04,-96),(w*.735,b.h*.285),(w*.505,b.h*.225)]; return [q],k
    def tail(ch,w,y0,y1,f,V=V):
        """꼬리. 칼금은 왼쪽 아래 한 변에만 넣어 몸의 오른쪽에서 흘러나온 획으로 보이게 한다"""
        put(ch,w,lambda b:f(b)[0],y0,y1,V=V); p,dl,dr=G[ch]; H.key='꼬리'+ch; b=Box(H,ch,w,y0,y1,V,T); k=f(b)[1]; c=(sum(a[0] for a in k)/4,sum(a[1] for a in k)/4)
        def grow(k,D):
            """네모의 변(아래, 오른쪽, 위, 왼쪽)을 저마다 D만큼 바깥으로"""
            o=[]
            for i in range(4): a,m,z=k[i-1],k[i],k[(i+1)%4]; u,w_=unit(sub(m,a)),unit(sub(z,m)); n1,n2=(u[1],-u[0]),(w_[1],-w_[0]); d,e=D[i-1],D[i]; o.append(meet((m[0]+n1[0]*d,m[1]+n1[1]*d),u,(m[0]+n2[0]*e,m[1]+n2[1]*e),w_))
            return o
        G[ch]=(settle(orient(tidy(op(op(p,paper(grow(k,(0,0,0,S))),PathOp.DIFFERENCE),paper(k),PathOp.UNION)))),dl,dr)
    tail('Q',712,-O,C+O,f)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y=h*.295; x=w-24; q=b.ring(V,y,x,h,None,None,(.24,.19),None)
        return [([(0,0),(V,0),(V*1.02,y-8),(w-V*1.36,0),(w,0),(w*.80,h*.375),(x,h*.475)]+q[2:-1]+[(0,h)],b.slot(V,y+T*.86,x-V*.94,h-T*.9))]
    put('R',645,f,V=206)
    def ess(b,cut=(.24,.17)):
        w,h,V,T=b.w,b.h,b.V,b.T*.95; y0,y1=b.y0,b.y1; g=(h-3*T)*.68; t=(h-2*g)/3; q=b.ring(0,y0,w,y1,(.13,.09),(.25,.18,.04),(.13,.09),(.25,.18,.04)); a,c=y0+t,y1-t-g      # 귀: 0-1 왼아래, 2-4 오른아래, 5-6 오른위, 7-9 왼위
        return [(q[1:5]+b.r(c,c+g,V*.98,x=w-3,x2=w-20,at=.42)+[(w-18,q[5][1])]+q[6:10]+b.l(a,a+g,w-V*.98,x=16,x2=3,at=.58)+[(12,q[0][1])],)]
    put('S',595,ess,-O,C+O)
    def f(b):
        w,h,V,T=b.w,b.h,b.V*1.03,b.T; c=w*(.5+b.pm('c',.004,.014)); return [([(c-V*.5,0),(c+V*.5,0),(c+V*.48,h-T*1.08),(w-10,h-T*.92),(w,h),(0,h),(10,h-T*1.02),(c-V*.52,h-T*.93)],)]
    put('T',554,f,V=236,T=198)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; q=b.ring(0,b.y0,w,h,(.2,.17,.03),(.2,.17),None,None); return [(q[:5]+[(w,h),*b.t(V,w-V,T*1.02,'W')[0:],(0,h)],)]
    put('U',650,f,-O,C)
    def f(b): w,h,V=b.w,b.h,b.V; a=V*.6; return [([(w/2-a,0),(w/2+a,0),(w,h),*b.t(V*1.08,w-V*1.08,h*.36,at=.5),(0,h)],)]
    put('V',655,f,V=236)
    def f(b):
        w,h,V=b.w,b.h,b.V*.93; c=w/2; return [([(w*.15,0),*b.b(w*.385,w*.615,h*.45),(w*.85,0),(w,h),*b.t(c+88,w-V,h*.40,at=.38),*b.t(V,c-88,h*.41,at=.62),(0,h)],)]
    put('W',960,f)
    def f(b): w,h,V=b.w,b.h,b.V*1.16; return [([(0,0),*b.b(V,w-V,h*.27),(w,0),(w*.735,h*.49),(w-12,h),*b.t(V,w-V,h*.735),(10,h),(w*.265,h*.51)],)]
    put('X',690,f)
    def f(b): w,h,V=b.w,b.h,b.V; c=w*(.5+b.pm('c',.004,.012)); return [([(c-V*.53,0),(c+V*.51,0),(c+V*.53,h*.345),(w,h),*b.t(V*1.13,w-V*1.13,h*.62),(0,h),(c-V*.52,h*.365)],)]
    put('Y',632,f,V=244)
    def zed(b): w,h,V,T=b.w,b.h,b.V,b.T; return [([(0,0),(w,0),(w-10,T*1.04),(V*1.36,T*.95),(w-6,h-T*.86),(w,h),(6,h),(16,h-T*1.03),(w-V*1.36,h-T*.95),(2,T*.88)],)]
    put('Z',600,zed)
    # ── 소문자
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; q=b.ring(0,0,w,h,(.17,.17),None,(.2,.2,.03),(.2,.16)); z=h*.565
        return [([q[1],(w,0),*q[3:7],(8,h-T*.86),(w-V*1.02,h*.672),(70,z),(0,z-62),q[0]],b.leaf((V*.92+w-V)/2,T*.8+(z-T*1.62)/2,(w-V*1.9)*1.1,max(z-T*1.62,S*2.1),3))]
    low('a',548,f,T=130)
    bowl=lambda b,x0,x1,y0,y1:b.leaf((x0+x1)/2,(y0+y1)/2,(y1-y0),max(x1-x0,S*2.2),88)
    def f(b): w,V,T=b.w,b.V,b.T; q=b.ring(0,0,w,X,None,(.26,.25,.035),(.25,.25),None); return [(q[:6]+[(V*1.02,X-12),(V*.98,b.y1),(5,b.y1)],bowl(b,V*1.02,w-V*.92,T*.86,X-T*.86))]
    low('b',560,f,0,A)
    def f(b):
        w,h=b.w,b.h; q=b.ring(0,b.y0,w,b.y1,(.27,.25,.05),(.24,.2),(.24,.2),(.28,.25,.05)); m=b.y0+h*.5; g=h*.41; k=[k for k,p in enumerate(q) if p[0]==w][0]+1
        return [(q[:k]+b.r(m-g/2,m+g/2,b.V*.96,'W',x=w-3,x2=w-12)+[(w-10,q[k][1])]+q[k+1:],)]
    low('c',490,f,-O,X+O)
    def f(b): w,V,T=b.w,b.V,b.T; q=b.ring(0,0,w,X,(.26,.25),None,None,(.25,.25,.035)); return [([q[1],(w,0),(w-5,b.y1),(w-V*.98,b.y1),(w-V*1.02,X-12)]+q[4:]+[q[0]],bowl(b,V*.92,w-V*1.02,T*.86,X-T*.86))]
    low('d',560,f,0,A)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y0,y1=b.y0,b.y1; q=b.ring(0,y0,w,y1,(.27,.25,.05),(.2,.13),(.27,.25,.05),(.27,.25)); a=y0+T*.88; g=h*.18; c=a+g+T*.7
        return [([q[2],(w-14,q[3][1]),(w-18,a-6),(V*.98,a+g*.62),(w-2,a+g)]+q[5:]+q[:2],b.leaf(w*.5,(c+y1-T*.8)/2,w-V*1.7,max(y1-T*.8-c,S*2.2),2))]
    low('e',550,f,-O,X+O,T=140)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; x=62; return [([(x+6,0),(x+V,0),(x+V*.98,X-T*.98),(w-22,X-T*.9),(w-16,X-2),(x+V*.96,X+26),(w-2,h-T*.88),(w,h),(x+92,h),(x,h-96),(x+2,X+2),(0,X-3),(5,X-T*.96),(x+4,X-T*.92)],)]
    low('f',400,f,0,A)
    def f(b):
        w,V,T=b.w,b.V,b.T; y0=b.y0; q=b.ring(0,34,w,X,(.26,.26,.03),None,None,(.25,.24)); e=b.ring(0,y0,w,X,None,(.22,.15),None,None)
        return [([(8,y0),e[1],e[2],(w,X),q[5],q[6],q[0],q[1],q[2],(w-V*1.04,y0+T*1.24),(14,y0+T*.86)],bowl(b,V*.92,w-V*1.0,34+T*.84,X-T*.84))]
    low('g',560,f,D,X)
    def arch(b,asc):
        w,V,T=b.w,b.V,b.T; q=b.ring(0,0,w,X,None,None,(.24,.2,.03),None); top=[(V*1.02,X-10),(V*.98,b.y1),(5,b.y1)] if asc else [(0,X)]; return [([(0,0),*b.b(V,w-V,X-T*1.02,'W'),(w,0),*q[2:5],*top],)]
    low('h',555,lambda b:arch(b,1),0,A)
    dot=lambda b,x0,x1,y:([(x0-2,y),(x1+4,y+6),(x1,y+T*.9),(x0+4,y+T*.88)],)
    low('i',208,lambda b:[([(0,0),(b.w,0),(b.w,X),(0,X)],),dot(b,0,b.w,X+S*1.2)],0,A)
    def f(b): w,V,T=b.w,b.V,b.T; e=b.ring(0,b.y0,w,X,None,(.3,.15),None,None); return [([(0,b.y0),e[1],e[2],(w,X),(w-V*1.02,X),(w-V,b.y0+T*1.02),(8,b.y0+T*.86)],),dot(b,w-V*1.02,w,X+S*1.2)]
    low('j',300,f,D,A)
    def f(b): w,V,h=b.w,b.V,X; return [([(0,0),(V,0),(V*1.02,h*.26),(w-V*1.32,0),(w,0),(w*.66,h*.52),(w-14,h),(w-V*1.34,h),(V*.98,h*.69),(V*1.01,b.y1),(0,b.y1)],)]
    low('k',580,f,0,A)
    low('l',208,lambda b:[([(0,0),(b.w,0),(b.w,b.h),(0,b.h)],)],0,A)
    def f(b): w,V,T=b.w,b.V*.95,b.T; q=b.ring(0,0,w,X,None,None,(.16,.2,.03),None); g=(w-3*V)/2; return [([(0,0),*b.b(V,V+g,X-T*1.02,'W'),*b.b(V*2+g,V*2+2*g,X-T*1.0,'W'),(w,0),*q[2:5],(0,X)],)]
    low('m',835,f)
    low('n',555,lambda b:arch(b,0))
    low('o',572,lambda b:oh(b,306,152,-7,-.06,.04),-O,X+O)
    def f(b): w,V,T=b.w,b.V,b.T; q=b.ring(0,0,w,X,None,(.26,.25),(.25,.25,.035),None); return [([(3,b.y0),(V*.98,b.y0),(V*1.02,10)]+q[1:-1]+[(0,X)],bowl(b,V*1.02,w-V*.92,T*.86,X-T*.86))]
    low('p',560,f,D,X)
    def f(b): w,V,T=b.w,b.V,b.T; q=b.ring(0,0,w,X,(.26,.25,.035),None,None,(.25,.25)); return [([q[2],(w-V*1.02,10),(w-V*.98,b.y0),(w-4,b.y0),(w,X)]+q[5:]+q[:2],bowl(b,V*.92,w-V*1.02,T*.86,X-T*.86))]
    low('q',560,f,D,X)
    def f(b): w,h,V,T=b.w,b.h,b.V,b.T; return [([(0,0),(V*1.02,0),(V*.98,h*.56),(w-16,h-T*1.12),(w,h),(V*1.42,h),(V*1.08,h-62),(V*.96,h),(0,h)],)]
    low('r',400,f,V=212,T=164)
    low('s',490,ess,-O,X+O)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; x=62; e=b.ring(x,0,w,h,(.24,.15),None,None,None); return [([e[1],(w-6,0),(w-14,T*.92),(x+V*.99,T*1.04),(x+V,X-T*.97),(w-16,X-T*.9),(w-10,X),(x+V*.98,X-6),(x+V*.95,h),(x+18,h-18),(x+4,X-2),(0,X-5),(4,X-T*.96),(x+2,X-T*.92),e[0]],)]
    low('t',400,f,0,704,V=210,T=158)
    def f(b): w,h,V,T=b.w,b.h,b.V,b.T; q=b.ring(0,0,w,h,(.22,.2,.03),None,None,None); return [([q[2],(w,0),(w,h),*b.t(V,w-V,T*1.02,'W'),(0,h)]+q[:2],)]
    low('u',555,f)
    def f(b): w,h,V=b.w,b.h,b.V; a=V*.58; return [([(w/2-a,0),(w/2+a,0),(w,h),*b.t(V*1.06,w-V*1.06,h*.36,at=.5),(0,h)],)]
    low('v',566,f,V=212)
    def f(b): w,h,V=b.w,b.h,b.V*.92; c=w/2; return [([(w*.15,0),*b.b(w*.38,w*.62,h*.44),(w*.85,0),(w,h),*b.t(c+76,w-V,h*.40,at=.38),*b.t(V,c-76,h*.41,at=.62),(0,h)],)]
    low('w',850,f)
    def f(b): w,h,V=b.w,b.h,b.V*1.14; return [([(0,0),*b.b(V,w-V,h*.26),(w,0),(w*.73,h*.49),(w-12,h),*b.t(V,w-V,h*.74),(10,h),(w*.27,h*.51)],)]
    low('x',590,f)
    def f(b): w,V,T=b.w,b.V,b.T; y0=b.y0; return [([(46,y0),(46+V*1.24,y0+6),(w,X),(w-V*1.07,X),(w*.5+12,X*.40),(V*1.08,X),(0,X),(w*.5-V*.60,4)],)]
    low('y',572,f,D,X,V=210)
    low('z',495,zed)
    # ── 묶은 글자와 북쪽 글자. 두 글자가 가운데 기둥 하나를 나눠 쓰고, 이음매에는 위아래에서 가위집을 낸다
    def eszett(b,g):
        """왼쪽 기둥이 위에서 넘어가 3처럼 두 번 휜다. 기둥과 오른쪽 사이는 밑까지 트인다"""
        w,h,V,T=b.w,b.y1,b.V,b.T; x=V+g; k=w-V*.94
        return [([(0,0),(V,0),(V*.97,h-T*1.14),(w*.59,h-T*.99),(w*.635,h*.675),(x+6,h*.555),(x+2,h*.452),(k,h*.305),(x+8,T*1.02),(x-2,b.y0),(w*.79,b.y0),(w,h*.16),(w,h*.345),(w-84,h*.50),(w*.93,h*.61),(w*.93,h*.80),(w*.73,h),(w*.25,h),(w*.07,h*.93),(0,h*.79)],)]
    low('ß',606,lambda b:eszett(b,56),-O,A,V=196)
    put('ẞ',684,lambda b:eszett(b,64),-O,C,V=212,T=160)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; g=(h-3*T)*.70; t=(h-2*g)/3; a=w*.485; m=a+V; xt=w*.355; X=lambda y:V*.97+xt*y/h; y0=T*.80; y1=y0+T*.86
        return [([(0,0),(V*.97,0),(X(y0),y0-5),(a,y0+5),(a-3,0),(w,0),*b.r(t,t+g,m,x=w-8,x2=w-28),*b.r(t*2+g,t*2+2*g,m,x=w-32,x2=w-10),(w-2,h),(xt,h)],[(X(y1)-2,y1+3),(a+3,y1-5),(a+5,min(h-T*1.1,(a-V*.97)/xt*h-14))])]
    put('Æ',930,f,V=206,T=152)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; g=(h-3*T)*.70; t=(h-2*g)/3; q=b.ring(0,0,w,h,(.17,.24,.045),None,None,(.17,.24,.045)); a=w*.405; m=a+V
        return [(q[:3]+[(w,0),*b.r(t,t+g,m,x=w-8,x2=w-28),*b.r(t*2+g,t*2+2*g,m,x=w-32,x2=w-10),(w-2,h)]+q[5:8],eye((V+a)/2,h/2,418,152,8,.06))]
    put('Œ',985,f,V=208,T=152)
    def tail_e(b,m,c,y0,y1):
        """æ œ의 오른쪽 e: 아래 이음매에서 시작해 위 이음매까지. c는 이음매의 자리"""
        w,V,T=b.w,b.V,b.T; h=y1-y0; a=y0+T*.92; g=h*.185
        return [(c-50,y0),(c-3,y0+66),(c+46,y0),(w-88,y0),(w-10,y0+T*.70),(w-15,a-4),(m,a+g*.60),(w-2,a+g),(w,y0+h*.73),(w*.935,y0+h*.93),(w*.875,y1),(c+56,y1),(c+4,y1-74),(c-50,y1)],eye((m+w-V*.80)/2,(a+g+T*.66+y1-T*.84)/2,1,1)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; a=w*.385; m=a+V*.96; c=(a+m)/2; q,_=tail_e(b,m,c,b.y0,b.y1); z=h*.565; ey=(b.y0+T*.92+h*.185+T*.66+b.y1-T*.84)/2
        return [([(0,z-74),(0,h*.17),(92,b.y0)]+q+[(112,b.y1),(10,h-T*.46),(12,h-T*.96),(a,h*.672),(72,z)],b.leaf((V*.62+a)/2,(T*.84+z-T*.84)/2+4,196,78,2),[(m+34,ey-8),((m+w-V*.8)/2+18,ey-54),(w-V*.80,ey+4),((m+w-V*.8)/2-10,ey+52)])]
    low('æ',872,f,-O,X+O,T=132)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; a=w*.40; m=a+V*.96; c=(a+m)/2; p,_=tail_e(b,m,c,b.y0,b.y1); q=b.ring(0,b.y0,w,b.y1,(.17,.25,.04),None,None,(.17,.25,.04)); ey=(b.y0+T*.92+h*.185+T*.66+b.y1-T*.84)/2
        return [(q[:3]+p+q[5:8],eye((V*.90+a)/2,(b.y0+b.y1)/2,292,134,-6,-.06),[(m+34,ey-8),((m+w-V*.8)/2+18,ey-54),(w-V*.80,ey+4),((m+w-V*.8)/2-10,ey+52)])]
    low('œ',900,f,-O,X+O,T=132)
    def slashed(ch,w,l,g,dx,r,z,V,y1):
        """빗금은 속에서는 가늘고 밖에서는 넓은 나비꼴 조각. 속공간이 두 쐐기로 갈린다"""
        put(ch,w,lambda b:[(b.ring(0,b.y0,b.w,b.y1,(.29,.25,.05),(.28,.26),(.29,.25,.05),(.28,.24)),eye(b.w*.5,(b.y0+b.y1)/2,l,g,0,0))],-O,y1,V=V); p=G[ch][0]; c,m=w*.5,(y1-O)/2; u=unit((dx,l*.5)); n=(-u[1],u[0]); R=(y1+O)/2/u[1]+r
        q=[(c-u[0]*R-n[0]*z[1],m-u[1]*R-n[1]*z[1]),(c-n[0]*z[0],m-n[1]*z[0]),(c+u[0]*R-n[0]*z[1],m+u[1]*R-n[1]*z[1]+7),(c+u[0]*R+n[0]*z[1],m+u[1]*R+n[1]*z[1]),(c+n[0]*z[0],m+n[1]*z[0]),(c-u[0]*R+n[0]*z[1],m-u[1]*R+n[1]*z[1]-6)]
        G[ch]=(settle(orient(tidy(op(p,paper(q),PathOp.UNION)))),0,0)
    slashed('Ø',712,452,296,128,52,(30,92),210,C+O); slashed('ø',572,330,250,112,46,(26,80),v,X+O)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y0,y1=h*.165,h*.815; q=b.ring(V,y0,w,y1,None,(.24,.24),(.24,.23),None)
        return [([(0,0),(V*1.02,0),(V*.97,y0-4)]+q[1:-1]+[(V*.98,y1+6),(V*1.01,h),(0,h)],b.slot(V,y0+T*.90,w-V*.96,y1-T*.92))]
    put('Þ',590,f)
    def f(b): w,V,T=b.w,b.V,b.T; q=b.ring(0,0,w,X,None,(.26,.25),(.25,.25,.035),None); return [([(3,b.y0),(V*.98,b.y0),(V*1.02,10)]+q[1:-1]+[(V*1.02,X-12),(V*.98,b.y1),(5,b.y1)],bowl(b,V*1.02,w-V*.92,T*.86,X-T*.86))]
    low('þ',560,f,D,A)
    def f(b):
        """o에서 솟은 목이 왼쪽으로 꺾이고, 목에 짧은 막대가 걸린다"""
        w=b.w; q=b.ring(0,b.y0,w,X*.93,(.27,.25,.04),(.28,.26),None,None); return [(q[:5]+[(w,X*.60),(w*.94,X*.89),(w*.61,b.y1),(w*.20,b.y1-12),(w*.315,X*.955),(0,X*.65)],eye(w*.49,X*.43,262,146,-6,-.05)),([(w*.05,X*1.115),(w*.075,X*.965),(w*1.03,X*1.20),(w*.985,X*1.36)],)]
    low('ð',566,f,-O,A)
    def f(b):
        """S의 윗부분이 작은 o로 이어진다"""
        w,h,T=b.w,b.y1,b.T*.98; q=b.ring(0,b.y0,w,X*.94,(.27,.25,.04),(.27,.25),None,None); return [(q[:5]+[(w,X*.60),(w*.85,X*.83),(w*.50,h-T*1.14),(w*.90,h-T*.93),(w*.93,h),(w*.25,h),(w*.07,h*.875),(w*.09,h*.735),(w*.25,X*.955),(0,X*.64)],eye(w*.5,X*.42,262,146,7,.05))]
    low('δ',556,f,-O,A)
    def f(b):
        w,h,V,T=b.w,b.y1,b.V,b.T; return [([(0,h*.25),(w*.05,h*.10),(w*.15,b.y0),(w*.39,b.y0),(w*.497,h*.13),(w*.61,b.y0),(w*.85,b.y0),(w*.955,h*.11),(w,h*.26),(w,h*.66),(w*.875,h),(w*.665,h-8),(w*.765,h*.56),(w*.75,T*1.03),(w*.60,T*.93),(w*.585,h*.79),(w*.415,h*.77),(w*.40,T*.95),(w*.25,T*1.04),(w*.238,h*.57),(w*.335,h-4),(w*.13,h),(0,h*.67)],)]
    low('ω',866,f,-O,X)
    def f(b): w,V,h=b.w,b.V,b.h; return [([(0,0),(V,0),(V*1.02,h*.26),(w-V*1.32,0),(w,0),(w*.66,h*.52),(w-14,h),(w-V*1.34,h),(V*.98,h*.71),(V*1.01,h),(0,h)],)]
    low('κ',572,f); G['ĸ']=G['κ']
    def f(b):
        """위에 길게 찔러 낸 고리가 있고 발이 오른쪽으로 빠진다"""
        w,h=b.w,b.y1; return [([(w*.13,h*.10),(w*.30,b.y0),(w*.72,b.y0),(w,h*.12),(w*.90,h*.265),(w*.64,h*.20),(w*.63,h*.33),(w*.97,h*.60),(w*.99,h*.86),(w*.80,h),(w*.46,h),(w*.22,h*.80),(w*.15,h*.44),(0,h*.375),(w*.03,h*.215),(w*.13,h*.255)],[(w*.48,h*.385),(w*.70,h*.60),(w*.70,h*.835),(w*.52,h*.74)])]
    low('ℓ',446,f,-O,A)
    # ── 그리스 글자. 이어 붙이지 않고 한 장에서 오린다
    P1=lambda ch,w,f,y0=0,y1=C,**k:put(ch,w,lambda b:[(lambda r:r if isinstance(r,tuple) else (r,))(f(b.w,b.h,b.V,b.T,b))],y0,y1,**k); p1=lambda ch,w,f,y0=0,y1=X,**k:P1(ch,w,f,y0,y1,**{**dict(V=v,T=t),**k})
    delta=lambda w,h,V,T,b:([(0,0),(w,0),(w-6,T*.60),(w*.5+V*.60,h),(w*.5-V*.62,h),(5,T*.54)],[(w*.5-128,T*1.0),(w*.5+130,T*.93),(w*.5+7,h-T*1.28)])
    P1('Δ',690,delta)
    P1('Θ',712,lambda w,h,V,T,b:(b.ring(0,b.y0,w,b.y1,(.29,.25,.05),(.28,.26),(.29,.25,.05),(.28,.24)),[(w*.5-84,C/2+56),(w*.5+88,C/2+47),(w*.5+10,C/2+226)],[(w*.5-90,C/2-50),(w*.5-9,C/2-222),(w*.5+82,C/2-59)]),-O,C+O,V=210)
    pi_=lambda w,h,V,T,b:[(0,b.y0),(V,b.y0),(V*1.03,b.y1-T*1.03),(w-V*1.03,b.y1-T*.96),(w-V,b.y0),(w,b.y0),(w,b.y1),(0,b.y1)]
    sig=lambda w,h,V,T,b:[(0,b.y0),(w,b.y0),(w-12,b.y0+T*1.10),(w*.53,b.y0+T*.95),(w*.79,b.y0+h*.505),(w*.52,b.y1-T*.94),(w-14,b.y1-T*1.08),(w-4,b.y1),(4,b.y1),(6,b.y1-T*.92),(w*.385,b.y0+h*.495),(0,b.y0+T*.94)]
    P1('Π',676,pi_); P1('∏',720,pi_,-60,790); P1('Σ',584,sig); P1('∑',640,sig,-60,790,T=180)
    P1('Φ',780,lambda w,h,V,T,b:([(w*.27,h*.125),(w*.5-94,h*.115),(w*.5-96,0),(w*.5+94,0),(w*.5+96,h*.12),(w*.74,h*.125),(w,h*.34),(w,h*.67),(w*.75,h*.875),(w*.5+96,h*.885),(w*.5+94,h),(w*.5-94,h),(w*.5-96,h*.88),(w*.26,h*.88),(0,h*.66),(0,h*.35)],[(w*.5-102,h*.5+118),(w*.5-218,h*.5+10),(w*.5-100,h*.5-122)],[(w*.5+102,h*.5+124),(w*.5+100,h*.5-116),(w*.5+216,h*.5-6)]))
    P1('Ψ',796,lambda w,h,V,T,b:[(w*.5-98,0),(w*.5+100,0),(w*.5+98,h*.20),(w*.80,h*.205),(w,h*.40),(w-6,h),(w-V*.88,h),(w-V*.96,h*.47),(w*.5+102,h*.415),(w*.5+96,h),(w*.5-98,h),(w*.5-102,h*.42),(V*.96,h*.485),(V*.90,h),(4,h),(0,h*.41),(w*.20,h*.21),(w*.5-98,h*.195)])
    P1('Ω',744,lambda w,h,V,T,b:[(0,0),(w*.415,0),(w*.41,T*.98),(V*1.02,h*.42),(V*1.04,h*.61),(w*.42,h-T*.98),(w*.60,h-T*1.01),(w-V*1.04,h*.60),(w-V*1.0,h*.40),(w*.595,T*.96),(w*.59,0),(w,0),(w-7,T*.84),(w*.865,T*.82),(w,h*.43),(w,h*.74),(w*.73,b.y1),(w*.28,b.y1),(0,h*.76),(0,h*.41),(w*.13,T*.83),(6,T*.86)],0,C+O)
    p1('α',618,lambda w,h,V,T,b:([(w*.26,b.y0),(w*.58,b.y0),(w*.725,X*.10),(w*.79,0),(w,0),(w*.88,X*.49),(w*.985,X),(w*.785,X),(w*.72,X*.895),(w*.59,b.y1),(w*.25,b.y1),(0,X*.75),(0,X*.25)],eye(w*.415,X*.5,300,146,7,.05)),-O,X+O)
    p1('β',588,lambda w,h,V,T,b:([(2,D),(V*.98,D),(V*1.02,-6),(w*.73,-9),(w,A*.155),(w,A*.37),(w-74,A*.525),(w*.955,A*.645),(w*.95,A*.83),(w*.73,A),(w*.24,A),(0,A*.82)],b.slot(V,T*.92,w-V*.96,A*.425),b.slot(V,A*.60,w*.955-V*.94,A-T*.90)),D,A)
    p1('γ',596,lambda w,h,V,T,b:[(w*.5-94,D),(w*.5+94,D),(w*.5+101,X*.15),(w,X),(w-V*1.03,X),(w*.5+4,X*.40),(V*1.03,X),(0,X),(w*.5-101,X*.13)],D,X)
    p1('ζ',520,lambda w,h,V,T,b:[(w*.41,D),(w*.75,D),(w*.965,-52),(w*.985,T*.70),(V*1.26,T*.99),(V*1.28,X*.45),(w,A-T*.93),(w*.965,A),(w*.06,A),(w*.085,A-T*.95),(w*.45,A-T*1.03),(0,X*.55),(0,X*.20),(w*.22,b.y0-D-6),(w*.50,-14)],D,A)
    p1('ξ',520,lambda w,h,V,T,b:[(w*.41,D),(w*.75,D),(w*.965,-52),(w*.985,T*.70),(V*1.24,T*.96),(V*1.20,A*.325),(w*.87,A*.445),(w*.865,A*.60),(V*1.14,A*.695),(w*.955,A-T*.90),(w*.945,A),(w*.22,A),(w*.025,A*.845),(w*.02,A*.64),(w*.13,A*.515),(0,A*.38),(0,A*.145),(w*.22,b.y0-D-6),(w*.50,-14)],D,A)
    p1('ς',516,lambda w,h,V,T,b:[(w*.41,D),(w*.75,D),(w*.965,-52),(w*.985,T*.70),(V*1.24,T*.99),(V*1.18,X*.56),(w-8,X-T*1.06),(w,X*.83),(w*.77,X),(w*.27,X),(0,X*.76),(0,X*.21),(w*.22,b.y0-D-6),(w*.50,-14)],D,X)
    p1('η',574,lambda w,h,V,T,b:[(0,0),(V,0),(V*1.02,X*.67),(w-V*1.04,X*.63),(w-V*.96,D),(w,D),(w-3,X*.77),(w*.80,X),(5,X)],D,X)
    p1('θ',580,lambda w,h,V,T,b:(b.ring(0,b.y0,w,b.y1,(.27,.22,.05),(.28,.23),(.27,.21,.04),(.28,.22)),[(w*.5-72,A/2+48),(w*.5+74,A/2+40),(w*.5+9,A/2+216)],[(w*.5-76,A/2-42),(w*.5-7,A/2-212),(w*.5+70,A/2-50)]),-O,A+O)
    p1('μ',592,lambda w,h,V,T,b:[(0,D),(V*.96,D),(V*1.0,-4),(w,2),(w,X),(w-V,X),(w-V*1.03,T*1.04),(V*1.01,T*.92),(V*.97,X),(0,X)],D,X); G['µ']=G['μ']
    p1('π',656,lambda w,h,V,T,b:[(w*.125,0),(w*.125+V*.93,0),(w*.135+V*.93,X-T*1.02),(w*.87-V*.93,X-T*.97),(w*.88-V*.93,0),(w*.885,0),(w*.87,X-T*.97),(w-7,X-T*.94),(w,X),(0,X),(7,X-T*1.0),(w*.12,X-T*.97)])
    p1('σ',636,lambda w,h,V,T,b:([(w*.25,b.y0),(w*.59,b.y0),(w*.86,X*.25),(w*.85,X*.62),(w*.775,X-T*.97),(w*.985,X-T*.90),(w,X),(w*.25,X),(0,X*.74),(0,X*.26)],eye(w*.425,X*.475,284,142,6,.05)),-O,X)
    p1('φ',716,lambda w,h,V,T,b:([(w*.27,b.y0-D-4),(w*.5-90,-12),(w*.5-92,D),(w*.5+90,D),(w*.5+92,-10),(w*.74,-8),(w,X*.27),(w,X*.72),(w*.75,X+8),(w*.5+92,X+11),(w*.5+90,A),(w*.5-90,A),(w*.5-92,X+9),(w*.26,X+8),(0,X*.71),(0,X*.28)],[(w*.5-98,X*.5+106),(w*.5-196,X*.5+8),(w*.5-96,X*.5-110)],[(w*.5+98,X*.5+110),(w*.5+96,X*.5-104),(w*.5+194,X*.5-6)]),D,A)
    p1('ψ',738,lambda w,h,V,T,b:[(w*.5-90,D),(w*.5+92,D),(w*.5+92,-8),(w*.79,-4),(w,X*.24),(w-4,X),(w-V*.86,X),(w-V*.92,X*.34),(w*.5+96,T*.95),(w*.5+90,A),(w*.5-90,A),(w*.5-96,T*.97),(V*.92,X*.355),(V*.86,X),(4,X),(0,X*.25),(w*.21,-3),(w*.5-92,-9)],D,A)
    # ── 숫자
    put('0',585,lambda b:round_(b,112,420,86),-O,C+O)
    def f(b): w,h,V,T=b.w,b.h,b.V,b.T; return [([(w-V*1.06,0),(w-4,0),(w,h),(w-V*.92,h),(0,h-T*.86),(12,h-T*1.82),(w-V*1.02,h-T*1.38)],)]
    put('1',372,f)
    def f(b): w,h,V,T=b.w,b.h,b.V,b.T; q=b.ring(0,0,w,h+O,None,None,(.25,.2,.045),(.25,.17)); return [([(0,0),(w,0),(w-8,T*1.02),(V*1.42,T*.95),(w-3,h*.455)]+q[2:7]+[(4,h*.575),(w-V*1.05,h-T*1.02),(0,T*1.12)],)]
    put('2',575,f)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y0,y1=b.y0,b.y1; q=b.ring(0,y0,w,y1,(.2,.1),(.26,.18,.04),None,None); p=b.ring(0,y0,w-20,y1,None,None,(.26,.18,.04),(.19,.1)); m=y0+h*.51
        return [([q[1],*q[2:5],(w-3,m-50),(w-84,m+2),(w-22,m+58),*p[2:7],(2,y1-T*.98),(w-V*1.05,y1-T*1.32),(w*.27,m+T*.42),(w*.255,m-T*.44),(w-V*1.0,y0+T*1.34),(0,y0+T*1.0),q[0]],)]
    put('3',570,f,-O,C+O)
    def f(b): w,h,V,T=b.w,b.h,b.V,b.T; x=w-52; y=h*.185; z=y+T*.92; return [([(x-V,0),(x,0),(x-3,y),(w,y+5),(w-8,z),(x-4,z-5),(x-6,h),(w*.40,h),(0,h*.40),(4,y),(x-V*1.01,y-5)],[(w*.325,z),(x-V*1.0,z+4),(x-V*1.03,h*.66)])]
    put('4',625,f,V=208,dr=8)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y0=b.y0; h=b.y1; q=b.ring(0,y0,w,h*.655,(.19,.13),(.26,.27,.04),(.26,.24),None)
        return [([q[1],*q[2:5],*q[5:7],(V*1.02,h*.60),(V*.99,h-T*1.0),(w-34,h-T*.92),(w-26,h),(26,h),(12,h*.395),(w-V*1.02,h*.318),(0,T*.98),q[0]],)]
    put('5',570,f,-O,C)
    def six(b):
        w,h,V,T=b.w,b.h,b.V,b.T; y0,y1=b.y0,b.y1; q=b.ring(0,y0,w,y1,(.27,.2),(.27,.2,.04),(.24,.13),(.33,.29,.05)); m=y0+h*.615
        return [([q[1],*q[2:5],(w,m-108),(w-128,m-4),(V*1.02,m-14),(V*1.12,y1-T*1.16),(w-26,y1-T*.98),(w-22,q[5][1]),q[6],*q[7:10],q[0]],b.leaf(w*.505,y0+(m-14)*.5,w-V*1.72,max(m-T*1.75,S*2.6),4))]
    put('6',580,six,-O,C+O)
    def f(b): w,h,V,T=b.w,b.h,b.V,b.T; return [([(62,0),(62+V*1.16,0),(w,h-T*.96),(w-5,h),(0,h),(6,h-T*1.06),(w-V*1.36,h-T*.96)],)]
    put('7',538,f,V=228,T=184)
    def f(b):
        w,h,V,T=b.w,b.h,b.V,b.T*.9; y0,y1=b.y0,b.y1; q=b.ring(0,y0,w,y1,(.25,.15),(.25,.15),None,None); p=b.ring(20,y0,w-20,y1,None,None,(.26,.16),(.26,.16)); m=y0+h*.52
        return [([q[1],q[2],q[3],(w-2,m-60),(w-70,m),(w-22,m+58),p[2],p[3],p[4],p[5],(22,m+62),(72,m+3),(2,m-58),q[0]],b.leaf(w*.5,y0+T+(m-y0-T*1.5)*.5,w-V*1.72,max(m-y0-T*1.5,S*2.4),3),b.leaf(w*.5,(m+T*.5+y1-T)/2,w-V*1.86,max(y1-m-T*1.5,S*2.3),-3))]
    put('8',585,f,-O,C+O,V=206)
    put('9',580,six,-O,C+O,seed='아홉'); p,a_,b_=G['9']; G['9']=(p.transform(-1,0,0,-1,580,C),a_,b_)
    # ── 부호
    def inset(q,d):
        """여러모꼴의 변을 모두 d만큼 안으로 옮긴다"""
        o=[]; n=len(q)
        for i in range(n):
            a,m,z=q[i-1],q[i],q[(i+1)%n]; u,x=unit(sub(m,a)),unit(sub(z,m)); o.append(meet((m[0]-u[1]*d,m[1]+u[0]*d),u,(m[0]-x[1]*d,m[1]+x[0]*d),x))
        return o
    M=354      # 한글의 한가운데 높이
    sq=lambda x0,y0,x1,y1,a=5,c=7:[(x0+a,y0),(x1,y0+c*.5),(x1-a,y1),(x0,y1-c)]
    dw,dh=176,152
    put('.',dw,lambda b:[(sq(0,0,dw,dh),)],0,dh)
    drop=lambda x,y:[(x+34,y-124),(x+dw,y+10),(x+dw-5,y+dh),(x,y+dh-7),(x+6,y),(x+66,y-6)]
    put(',',dw,lambda b:[(drop(0,0),)],-124,dh); put(':',dw,lambda b:[(sq(0,0,dw,dh),),(sq(2,372,dw-2,372+dh,-5,-6),)],0,372+dh); put(';',dw,lambda b:[(drop(0,0),),(sq(2,372,dw-2,372+dh,-5,-6),)],-124,372+dh)
    put('…',3*dw*.86+124,lambda b:[(sq(i*(dw*.86+62),0,i*(dw*.86+62)+dw*.86,dh*.9,5-4*i,7-5*i),) for i in range(3)],0,dh*.9)
    put('·',dw,lambda b:[(sq(0,M-dh/2,dw,M+dh/2),)],M-dh/2,M+dh/2)
    put('•',310,lambda b:[(b.ring(0,b.y0,b.w,b.y1,(.3,.3),(.3,.28),(.28,.3),(.3,.3)),)],M-150,M+150)
    wed=lambda x,w,y0,y1:[(x+w*.24,y0),(x+w*.80,y0+6),(x+w,y1),(x,y1-5)]
    Q_=C+70; dq=202      # 따옴표의 윗선. 한글의 윗선 가까이
    put("'",204,lambda b:[(wed(0,204,Q_-340,Q_),)],Q_-340,Q_); put('"',450,lambda b:[(wed(0,198,Q_-340,Q_),),(wed(252,198,Q_-336,Q_),)],Q_-340,Q_)
    nine=lambda x,y:[(x+34,y-163),(x+dq,y+9),(x+dq-6,y+163),(x,y+157),(x+7,y),(x+69,y-7)]; six_=lambda x,y:[(2*x+dq-a,2*y-c) for a,c in nine(x,y)]
    put_=lambda ch,w,f:put(ch,w,f,Q_-326,Q_); y_=Q_-163; put_('’',dq,lambda b:[(nine(0,y_),)]); put_('‘',dq,lambda b:[(six_(0,y_),)]); put_('”',dq*2+48,lambda b:[(nine(0,y_),),(nine(dq+48,y_),)]); put_('“',dq*2+48,lambda b:[(six_(0,y_),),(six_(dq+48,y_),)])
    e=dh+S*1.15
    put('!',232,lambda b:[([(38,e),(b.w-34,e+6),(b.w,C),(0,C)],),(sq(26,0,206,dh),)])
    def f(b):
        w,h=b.w,b.h; x=w*.285; q=b.ring(0,0,w,h+O,None,None,(.26,.2,.045),(.25,.17))
        return [([(x,e),(x+V*1.0,e-5),(x+V*.98,h*.385),(w-2,h*.53)]+q[2:7]+[(4,h*.585),(w-V*1.05,h-T*1.04),(x-5,h*.435)],),(sq(x+12,0,x+V-14,dh),)]
    put('?',545,f)
    put('-',320,lambda b:[(sq(0,b.y0,b.w,b.y1,6,8),)],238,238+T*.86); put('–',540,lambda b:[(sq(0,b.y0,b.w,b.y1,8,10),)],238,238+T*.86); put('—',940,lambda b:[(sq(0,b.y0,b.w,b.y1,9,12),)],238,238+T*.86); put('_',560,lambda b:[(sq(0,b.y0,b.w,b.y1,6,8),)],-196,-72)
    put('/',470,lambda b:[([(0,b.y0),(182,b.y0),(b.w,b.y1),(b.w-178,b.y1)],)],-86,796); put('\\',470,lambda b:[([(b.w-182,b.y0),(b.w,b.y0),(178,b.y1),(0,b.y1)],)],-86,796); put('|',152,lambda b:[(sq(0,b.y0,b.w,b.y1),)],-150,858)
    y0,y1=-116,824; hh=y1-y0
    def f(b): w=b.w; return [([(w-108,y0),(w,y0+26),(V*.80,y0+hh*.30),(V*.76,y0+hh*.70),(w-6,y1-22),(w-122,y1),(6,y0+hh*.735),(0,y0+hh*.27)],)]
    flip=lambda ch,to,w:(put(ch,w,PF[ch],*PY[ch],seed=to), G.__setitem__(to,(orient(G.pop(ch)[0].transform(-1,0,0,1,w,0)),0,0)), put(ch,w,PF[ch],*PY[ch]))
    PF,PY={},{}
    def pair(a,z,w,f,y0=y0,y1=y1): PF[a],PY[a]=f,(y0,y1); flip(a,z,w)
    pair('(',')',285,f)
    pair('[',']',290,lambda b:[([(0,y0),(b.w,y0),(b.w-7,y0+T*.86),(V*.80,y0+T*.80),(V*.77,y1-T*.84),(b.w-12,y1-T*.78),(b.w,y1),(4,y1)],)])
    def f(b): w=b.w; x=78; return [([(w-10,y0),(w,y0+T*.80),(x+V*.80,y0+T*.92),(x+V*.76,M-88),(x+V*.60,M),(x+V*.78,M+92),(x+V*.82,y1-T*.88),(w,y1-T*.78),(w-8,y1),(x+58,y1),(x,y1-84),(x+4,M+66),(0,M+4),(x+2,M-60),(x-2,y0+88),(x+62,y0)],)]
    pair('{','}',350,f)
    def f(b): w=b.w; return [([(w-V*.52,y0),(w,y0+42),(V*.80,y0+hh*.22),(V*.77,y1-hh*.23),(w-5,y1-46),(w-V*.55,y1),(3,y1-hh*.17),(0,y0+hh*.16)],)]
    pair('〔','〕',305,f)
    ang=lambda w,y0,y1,a:(lambda b:[([(w-a*.98,y0),(w,y0+a*.50),(a*1.34,(y0+y1)/2+b.pm('q',2,8)),(w-5,y1-a*.52),(w-a*1.02,y1),(0,(y0+y1)/2)],)])
    pair('<','>',430,ang(430,M-262,M+262,168),M-262,M+262)
    pair('‹','›',265,ang(265,96,520,130),96,520); pair('〈','〉',330,ang(330,y0,y1,150)); 
    def two(w,y0,y1,a,d): return lambda b:[(ang(w,y0,y1,a)(b)[0][0],),([(x+d,y) for x,y in ang(w,y0,y1,a)(b)[0][0]],)]
    pair('«','»',265+212,two(265,96,520,130,212),96,520); pair('《','》',310+214,two(310,y0,y1,128,214))
    def hook(w,h,a,c): return [(0,y1-h),(a,y1-h+6),(a*.97,y1-c*1.02),(w-9,y1-c*.95),(w,y1),(4,y1)]
    def turn(a,z,w,f):
        """왼 낫표를 반 바퀴 돌려 오른 낫표로"""
        put(a,w,f,y0,y1,seed=z); G[z]=(G.pop(a)[0].transform(-1,0,0,-1,w,y0+y1),0,0); put(a,w,f,y0,y1)
    turn('「','」',345,lambda b:[(hook(345,560,V*.70,T*.84),)])
    def f(b):
        """굵은 갈고리 속을 가윗밥 너비로만 도려낸다"""
        w,h,a,c=392,610,236,214; g=S*1.5; d=(a-g)/2; e=(c-g)/2; q=hook(w,h,a,c); y=y1-h
        return [(q,[(d+4,y+d*.86),(a-d+3,y+d*.94),(a-d-3,y1-c+e+4),(w-d*.86,y1-c+e-5),(w-d*.80,y1-e+3),(d-3,y1-e-4)])]
    turn('『','』',392,f)
    def f(b): w=b.w; return [([(0,y0),(w,y0),(w*.56,y0+hh*.24),(w*.44,M-6),(w*.58,y1-hh*.25),(w-6,y1),(0,y1)],)]
    pair('【','】',330,f)
    # 셈표
    c=M+8; t2=T*.86
    put('+',520,lambda b:[([(b.w/2-t2*.56,b.y0),(b.w/2+t2*.54,b.y0),(b.w/2+t2*.56,c-t2*.5),(b.w,c-t2*.46),(b.w-6,c+t2*.52),(b.w/2+t2*.54,c+t2*.48),(b.w/2+t2*.50,b.y1),(b.w/2-t2*.54,b.y1),(b.w/2-t2*.56,c+t2*.52),(0,c+t2*.48),(5,c-t2*.52),(b.w/2-t2*.53,c-t2*.48)],)],c-260,c+260)
    def f(b): w=b.w; k=112; m=w/2; y=c; r=w/2; return [([(k,b.y0),(m+4,y-k*1.04),(w-k*.96,b.y0),(w,b.y0+k),(m+k*1.03,y+3),(w,b.y1-k*.95),(w-k,b.y1),(m-3,y+k*1.02),(k*.95,b.y1),(0,b.y1-k),(m-k*1.02,y-4),(0,b.y0+k*.97)],)]
    put('×',470,f,c-235,c+235)
    bar=lambda w,y,a=6:sq(0,y-t2/2,w,y+t2/2,a,9)
    put('−',520,lambda b:[(bar(b.w,c),)],c-t2/2,c+t2/2)
    put('=',520,lambda b:[(bar(b.w,c-t2*.5-S*1.25),),(bar(b.w,c+t2*.5+S*1.25,-6),)],c-t2-S*1.25,c+t2+S*1.25); put('÷',520,lambda b:[(bar(b.w,c),),(sq(b.w/2-80,c-t2/2-S*1.2-136,b.w/2+82,c-t2/2-S*1.2),),(sq(b.w/2-82,c+t2/2+S*1.2,b.w/2+80,c+t2/2+S*1.2+136,-5,-6),)],c-t2/2-S*1.2-136,c+t2/2+S*1.2+136)
    put('±',520,lambda b:[(bar(b.w,58),),([(a,y+0) for a,y in [(b.w/2-t2*.56,58+t2/2+S*1.2),(b.w/2+t2*.54,58+t2/2+S*1.2),(b.w/2+t2*.56,c),(b.w,c+4),(b.w-6,c+t2),(b.w/2+t2*.54,c+t2*.97),(b.w/2+t2*.5,b.y1),(b.w/2-t2*.54,b.y1),(b.w/2-t2*.56,c+t2),(0,c+t2*.96),(5,c-3),(b.w/2-t2*.53,c+2)]],)],58-t2/2,660)
    def f(b):
        w=b.w; g=w*.29; return [([(0,b.y0+70),(w*.17,b.y0+38),(w*.36,b.y1-T*.98),(w*.60,b.y0),(w*.80,b.y0+4),(w,b.y1-66),(w*.83,b.y1-30),(w*.68,b.y0+T*.94),(w*.42,b.y1),(w*.20,b.y1-4)],)]
    put('~',560,f,c-138,c+138)
    put('^',430,lambda b:[([(0,b.y0),(150,b.y0),(b.w/2+4,b.y0+150),(b.w-152,b.y0),(b.w,b.y0),(b.w/2+86,b.y1),(b.w/2-80,b.y1)],)],C-300,C); put('`',250,lambda b:[([(142,b.y0),(b.w,b.y0+5),(172,b.y1),(0,b.y1-4)],)],C-170,C)
    def star(cx,cy,R,r,n,a0=90,k='*',j=.05):
        o=[]
        for i in range(2*n): d=math.radians(a0+180/n*i+H.pm(k+'%da'%i,.5,3)); q=(R if i%2==0 else r)*(1+H.pm(k+'%dr'%i,.2*j,j)); o.append((cx+q*math.cos(d),cy+q*math.sin(d)))
        return o
    def f(b):
        """별표: 다섯 팔의 끝을 곧게 자른다"""
        w=b.w; cy=(b.y0+b.y1)/2; o=[]; R,r=w*.52,w*.155
        for i in range(5): d=math.radians(90+72*i+b.pm('%d'%i,.5,3)); u=(math.cos(d),math.sin(d)); n=(-u[1],u[0]); z=w*.135; o+=[(w/2+u[0]*R-n[0]*z,cy+u[1]*R-n[1]*z),(w/2+u[0]*R*.98+n[0]*z,cy+u[1]*R*.98+n[1]*z)]; g=d+math.radians(36); o.append((w/2+r*math.cos(g),cy+r*math.sin(g)))
        return [(o,)]
    put('*',400,f,C-400,C)
    def f(b):
        w,h=b.w,b.h; a,k=150,146; x=lambda x,y:x+.10*y; B=[]
        for i in(0,1): c_=w*(.285+.355*i); B.append(([(x(c_-a/2,0),0),(x(c_+a/2,0),0),(x(c_+a/2-4,h),h),(x(c_-a/2+3,h),h)],))
        for i in(0,1): y=h*(.31+.375*i); B.append((sq(0 if i else 6,y-k/2,w-(0 if i else 10),y+k/2,-5+9*i,8),))
        return B
    put('#',792,f)
    def f(b):
        q=ess(b)[0][0]; w=b.w; a=V*.46; return [(q,),([(w/2-a/2,-96),(w/2+a/2,-92),(w/2+a/2-3,T*.5),(w/2-a/2-3,T*.5)],),([(w/2-a/2+6,C-T*.5),(w/2+a/2+6,C-T*.5),(w/2+a/2+3,C+92),(w/2-a/2+4,C+96)],)]
    put('$',595,f,-O,C+O)
    def f(b):
        w,h=b.w,b.h; r=lambda x,y,k:(b.ring(x,y,x+400,y+414,(.29,.27),(.27,.27),(.29,.27),(.27,.27)),eye(x+200,y+207,214,106,k,.05*(1 if k>0 else -1))); return [r(0,h-414+O,7),r(w-400,-O,-6),([(w*.5-276,-14),(w*.5-78,-8),(w*.5+276,h+12),(w*.5+80,h+8)],)]
    put('%',1072,f)
    def f(b):
        w,h=b.w,b.h; Y0,Y1=-O,h+O
        return [([(140,Y0),(430,Y0+4),(488,58),(w-262,0),(w,0),(w-148,h*.225),(w-3,h*.40),(w-104,h*.545),(w*.605,h*.425),(w*.555,h*.475),(510,h*.605),(508,h-118),(392,Y1),(188,Y1),(66,h-104),(62,h*.635),(122,h*.53),(0,h*.395),(4,h*.16)],b.leaf(w*.335,h*.235,200,88,14),b.leaf(287,h*.735,142,84,4))]
    put('&',745,f)
    def f(b):
        """바깥 고리는 오른쪽 아래에서 끊기고, 가운데 a의 다리가 고리에 이어진다"""
        w=b.w; Y0,Y1=b.y0,b.y1; r=(.27,.27,.05); q=b.ring(0,Y0,w,Y1,r,(.27,.2),r,r); a=132; n=a*.9; x=w-a; i=b.ring(a,Y0+n,x,Y1-n,(.25,.25,.05),None,(.25,.25,.05),(.25,.25,.05)); g=58; j0=Y0+n+g; j1=Y1-n-g; x1=x-g-14
        return [(q,i)],[*b.ring(a+g,j0,x1,j1,(.27,.27),None,(.14,.12),(.27,.27))],b.leaf(a+g+(x1-a-g)*.42,(j0+j1)/2,205,98,80),[(x1-60,j0),(w-22,j0+8),(w-30,j0+118),(x1-50,j0+110)],[(x1-30,Y0+n),(w+40,Y0+n-46),(w+40,j0+2),(x1-30,j0-2)]
    put('@',930,lambda b:f(b)[0],-112,790); H.key='로마자@'; b=Box(H,'@',930,-112,790,V,T); _,body,hole,leg,gap=f(b); q=op(op(G['@'][0],paper(gap),PathOp.DIFFERENCE),op(paper(body),paper(leg),PathOp.UNION),PathOp.UNION); G['@']=(settle(orient(tidy(op(q,paper(hole),PathOp.DIFFERENCE)))),0,0)
    # 돈
    def bar_on(ch,p,x0,x1,ys,k,g=0):
        """가로줄을 얹는다. g가 있으면 그만한 틈을 두른다"""
        H.key='줄'+ch
        for i,y in enumerate(ys):
            z=H.pm('z%d'%i,3,8); q=[(x0,y-z),(x1,y+z*.4),(x1-6,y+k+z*.3),(x0+5,y+k-z)]
            if g: p=op(p,paper([(x0-60,y-g-z),(x1+60,y-g+z*.4),(x1+60,y+k+g+z*.3),(x0-60,y+k+g-z)]),PathOp.DIFFERENCE)
            p=op(p,paper(q),PathOp.UNION)
        G[ch]=(settle(orient(tidy(p))),0,0)
    bar_on('₩',G['W'][0],-40,1000,(290,),92,34)
    def f(b):
        w,h=b.w,b.h; q=b.ring(0,b.y0,w,b.y1,(.27,.23,.05),(.25,.17),(.24,.16),(.28,.23,.05)); k=[k for k,p in enumerate(q) if p[0]==w][0]+1
        return [(q[:k]+[(w-6,198),(w*.57,240),(V*.96,252),(V*1.0,484),(w*.57,502),(w-4,532),(w-8,q[k][1])]+q[k+1:],)]
    put('€',632,f,-O,C+O); bar_on('€',G['€'][0],-62,438,(320,),92)      # ₩ £는 칼금으로 떼어도 몸이 남지만, € ¥는 입이 막히고 줄기가 끊겨 줄을 몸에 붙인다
    bar_on('¥',G['Y'][0],56,576,(118,),100)
    def f(b):
        w,h=b.w,b.h; x=70; q=b.ring(x-10,0,w,h+O,None,None,(.28,.2,.04),(.28,.22,.04)); i=[p for p in q[2:]]
        return [([(0,0),(w-6,0),(w,T*1.06),(x+V*1.02,T*.98),(x+V*1.0,h-T*1.18),(w-V*.92,h-T*1.02),(w-V*.90,h-T*1.62),(w-6,h-T*1.66)]+i[1:]+[(x-6,T*.98),(4,T*.94)],)]
    put('£',610,f); bar_on('£',G['£'][0],-22,480,(252,),90,34)
    for c_ in 'ÐĐ': bar_on(c_,G['D'][0],-66,300,(320,),88,32)
    a_=G['d'][0].bounds; bar_on('đ',G['d'][0],a_[2]-v-76,a_[2]+58,(577,),74,28); bar_on('ħ',G['h'][0],-58,v+76,(577,),74,28); bar_on('Ħ',G['H'][0],-50,710,(508,),82,32); a_=G['T'][0].bounds; m_=(a_[0]+a_[2])/2; bar_on('Ŧ',G['T'][0],m_-206,m_+206,(262,),86,32); a_=G['t'][0].bounds; bar_on('ŧ',G['t'][0],a_[0]-18,a_[0]+344,(226,),72,28)
    def f(b):
        w,h,V,T=b.w,b.h,b.V*.92,b.T*.80; Y0,Y1=b.y0,b.y1; m=(Y0+Y1)/2; q=b.ring(0,Y0,w,Y1,(.13,.06),(.24,.12,.03),(.13,.06),(.24,.12,.03))
        return [([*q[1:5],(w-6,Y0+h*.36),(w-34,Y0+h*.415),(w-2,Y0+h*.475),(w-4,Y0+h*.60),(w*.64,Y0+h*.705),(V*1.0,Y0+h*.775),(w-18,Y1-T*.95),(w-14,q[5][1]),*q[6:10],(6,Y0+h*.64),(34,Y0+h*.585),(2,Y0+h*.525),(4,Y0+h*.40),(w*.36,Y0+h*.295),(w-V*1.0,Y0+h*.225),(18,Y0+T*.95),(14,q[0][1])],b.leaf(w/2,m,215,92,-24))]
    put('§',500,f,-120,812)
    # 테두리 안의 글자
    def ringed(ch,src,k,cx=0):
        D_=850; H.key='고리'+ch; H.bx=(0,0,D_,D_); b=Box(H,ch,D_,-60,-60+D_,V,T); q=b.ring(0,-60,D_,-60+D_,(.29,.29,.05),(.29,.29,.05),(.29,.29,.05),(.29,.29,.05)); p=G[src][0]; B=p.bounds; z=k/(B[3]-B[1]); p=p.transform(z,0,0,z,D_/2-(B[0]+B[2])/2*z+cx,-60+D_/2-(B[1]+B[3])/2*z)
        G[ch]=(settle(orient(op(paper(q,inset(q,86)),p,PathOp.UNION))),0,0)
    ringed('©','C',470); ringed('®','R',430,6); ringed('℗','P',430,4)
    a_,b_=G['T'][0],G['M'][0]; z=.50; G['™']=(settle(orient(op(a_.transform(z,0,0,z,0,C-C*z),b_.transform(z,0,0,z,600*z+30,C-C*z),PathOp.UNION))),0,0)
    put('°',300,lambda b:[(b.ring(0,b.y0,b.w,b.y1,(.29,.29),(.28,.29),(.29,.28),(.29,.29)),eye(b.w/2,(b.y0+b.y1)/2,152,88,5,.05))],C-292,C+O)
    # 그림 부호
    big=lambda b:b.ring(0,b.y0,b.w,b.y1,(.29,.29,.05),(.28,.29,.05),(.29,.28,.05),(.29,.29,.05)); r=390; lo,up=M-r,M+r
    put('●',2*r,lambda b:[(big(b),)],lo,up); put('○',2*r,lambda b:[(lambda q:(q,inset(q,112)))(big(b))],lo,up)
    sqr=lambda b:sq(0,b.y0,b.w,b.y1,9,12); z=355
    put('■',2*z,lambda b:[(sqr(b),)],M-z,M+z); put('□',2*z,lambda b:[(sqr(b),inset(sq(0,b.y0,b.w,b.y1,-7,-8),112))],M-z,M+z)
    tri=lambda b:[(0,b.y0),(b.w,b.y0+8),(b.w/2+44,b.y1),(b.w/2-36,b.y1-4)]
    for a,z_ in(('▲','▼'),('△','▽')):
        f=(lambda b:[(tri(b),)]) if a=='▲' else (lambda b:[(tri(b),inset(tri(b),108))])
        put(a,800,f,M-360,M+360,seed=z_); G[z_]=(G.pop(a)[0].transform(1,0,0,-1,0,2*M),0,0); put(a,800,f,M-360,M+360)
    dia=lambda b:[(b.w/2+6,b.y0),(b.w,M+9),(b.w/2-8,b.y1),(0,M-7)]
    put('◆',760,lambda b:[(dia(b),)],M-400,M+400); put('◇',760,lambda b:[(dia(b),inset(dia(b),104))],M-400,M+400)
    st=lambda b:star(b.w/2,M-26,b.w*.515,b.w*.255,5,90,'별'); 
    put('★',840,lambda b:[(st(b),)],M-400,M+410); put('☆',840,lambda b:[(st(b),inset(st(b),74))],M-400,M+410)
    def f(b): w=b.w; a=T*.60; return [([(0,M-a*.96),(w*.50,M-a),(w*.485,M-262),(w*.60,M-280),(w,M+6),(w*.595,M+282),(w*.49,M+258),(w*.505,M+a),(5,M+a*1.03)],)]
    put('→',820,f,M-282,M+282); put('←',820,f,M-282,M+282,seed='왼'); G['←']=(orient(G['←'][0].transform(-1,0,0,1,820,0)),0,0)
    put('↑',820,f,M-282,M+282,seed='위'); G['↑']=(G['↑'][0].transform(0,1,-1,0,0,0),0,0); q=G['↑'][0]; B=q.bounds; G['↑']=(q.transform(1,0,0,1,-B[0],M-(B[1]+B[3])/2),0,0)
    put('↓',820,f,M-282,M+282,seed='밑'); q=G['↓'][0].transform(0,-1,1,0,0,0); B=q.bounds; G['↓']=(q.transform(1,0,0,1,-B[0],M-(B[1]+B[3])/2),0,0)
    # 두 갈래 화살표와 셈 부호
    def f(b): w=b.w; a=T*.56; return [([(0,M+4),(w*.33,M-268),(w*.42,M-250),(w*.405,M-a*.96),(w*.60,M-a),(w*.585,M-252),(w*.675,M-268),(w,M-3),(w*.67,M+264),(w*.58,M+250),(w*.597,M+a),(w*.40,M+a*1.02),(w*.415,M+254),(w*.325,M+268)],)]
    put('↔',900,f,M-268,M+268); put('↕',900,f,M-268,M+268,seed='위'); q=G['↕'][0].transform(0,1,-1,0,0,0); B=q.bounds; G['↕']=(q.transform(1,0,0,1,-B[0],M-(B[1]+B[3])/2),0,0)
    def f(b): w=b.w; a=T*.94; return [([(0,M-a*.97),(w*.52,M-a),(w*.505,M-278),(w*.61,M-296),(w,M+5),(w*.605,M+296),(w*.51,M+274),(w*.525,M+a),(6,M+a*1.02),(9,M+a*.24),(w*.62,M+a*.21),(w*.615,M-a*.22),(5,M-a*.18)],)]
    put('⇒',880,f,M-296,M+296); put('⇐',880,f,M-296,M+296,seed='왼'); G['⇐']=(orient(G['⇐'][0].transform(-1,0,0,1,880,0)),0,0)
    def f(b): w=b.w; a=T*.94; return [([(0,M+3),(w*.32,M-290),(w*.415,M-270),(w*.40,M-a*.98),(w*.60,M-a),(w*.587,M-272),(w*.685,M-290),(w,M-4),(w*.68,M+288),(w*.585,M+270),(w*.598,M+a),(w*.40,M+a*1.01),(w*.412,M+272),(w*.315,M+290)],[(w*.32,M-a*.20),(w*.315,M+a*.23),(w*.68,M+a*.20),(w*.685,M-a*.22)])]
    put('⇔',980,f,M-290,M+290)
    P1('∇',690,lambda w,h,V,T,b:([(w*.5-V*.60,0),(w*.5+V*.62,0),(w-5,h-T*.55),(w,h),(0,h),(6,h-T*.60)],[(w*.5-7,T*1.28),(w*.5+128,h-T*.96),(w*.5-130,h-T*1.0)]))
    P1('√',700,lambda w,h,V,T,b:[(w*.215,b.y0),(w*.42,b.y0),(w*.625,b.y1-138),(w-6,b.y1-128),(w,b.y1),(w*.475,b.y1),(w*.315,250),(w*.235,476),(6,462),(0,330),(w*.108,336)],-40,806)
    P1('∫',470,lambda w,h,V,T,b:[(w*.16,b.y0),(w*.46,b.y0),(w*.645,b.y0+112),(w*.655,642),(w*.725,694),(w*.77,612),(w,628),(w*.985,746),(w*.83,b.y1),(w*.535,b.y1),(w*.35,b.y1-112),(w*.335,44),(w*.27,-10),(w*.235,74),(0,60),(w*.015,-52)],-142,834)
    q=G['∫'][0]; G['∬']=(settle(H.union([q,q.transform(1,0,0,1,352,0)])),0,0)
    B=q.bounds; e8=lambda r:[((B[0]+B[2])/2+r*x,(B[1]+B[3])/2+r*y*1.04) for x,y in((-.42,-1),(.45,-.97),(1,-.40),(.97,.44),(.41,1),(-.45,.96),(-1,.38),(-.97,-.45))]; G['∮']=(settle(orient(tidy(H.union([q,paper(e8(236),e8(158))])))),0,0)
    P1('∞',900,lambda w,h,V,T,b:([(w*.13,b.y0),(w*.355,b.y0+6),(w*.5,M-116),(w*.64,b.y0),(w*.87,b.y0+4),(w,M-104),(w,M+112),(w*.865,b.y1),(w*.65,b.y1-5),(w*.5,M+118),(w*.36,b.y1),(w*.135,b.y1-4),(0,M+106),(0,M-112)],[(w*.262-104,M+4),(w*.262+6,M-70),(w*.262+100,M-5),(w*.262-8,M+72)],[(w*.738-102,M-6),(w*.738-6,M-72),(w*.738+106,M+6),(w*.738+8,M+70)]),M-222,M+222)
    P1('∝',770,lambda w,h,V,T,b:([(118,b.y0),(320,b.y0+6),(452,M-116),(576,b.y0),(w-10,b.y0+5),(w,M-88),(572,M-5),(w-14,M+92),(w-3,b.y1),(584,b.y1-5),(452,M+118),(324,b.y1),(122,b.y1-4),(0,M+106),(0,M-112)],[(236-104,M+4),(236+6,M-70),(236+100,M-5),(236-8,M+72)]),M-222,M+222)
    P1('∠',660,lambda w,h,V,T,b:[(0,b.y0),(w,b.y0),(w-5,b.y0+126),(w*.40,b.y0+136),(w*.87,b.y1-78),(w*.70,b.y1),(4,b.y0+98)],40,560)
    def f(b): w,y0,y1=b.w,b.y0,b.y1; return [([(w*.47,y0),(w*.55,y0+6),(w,M+58),(w-6,y1-122),(w*.83,y1),(w*.63,y1-8),(w*.505,y1-168),(w*.37,y1),(w*.165,y1-6),(0,y1-130),(6,M+44)],)]
    put('♥',800,f,M-372,M+352)
    put('、',230,lambda b:[([(b.w-92,b.y0),(b.w,b.y0+74),(98,b.y1),(0,b.y1-92)],)],-104,120)
    put('。',250,lambda b:[(b.ring(0,b.y0,b.w,b.y1,(.29,.29),(.28,.29),(.29,.28),(.29,.29)),b.leaf(b.w/2,(b.y0+b.y1)/2,128,70,58))],-96,154)
    def f(b):
        w=b.w; k=100; y=M; r=w/2; X_=[([(k,b.y0),(r+3,y-k*1.03),(w-k*.96,b.y0),(w,b.y0+k),(r+k*1.03,y+3),(w,b.y1-k*.95),(w-k,b.y1),(r-3,y+k*1.02),(k*.95,b.y1),(0,b.y1-k),(r-k*1.02,y-4),(0,b.y0+k*.97)],)]; d=64; z=r*.80
        return X_+[(sq(r+a*z-d,y+c_*z-d,r+a*z+d,y+c_*z+d,5*(a or 1),6*(c_ or -1)),) for a,c_ in((0,1),(0,-1),(1,0),(-1,0))]
    put('※',800,f,M-400,M+400)
    return G
def accent(H):
    """글자 위에 얹는 부호. 줄여 쓰면 여위므로 굵기를 지켜 따로 오린다"""
    P=lambda *q:settle(paper(list(q))); two=lambda a,b:op(a,b,PathOp.UNION); G={}
    G['´']=P((0,0),(134,5),(252,142),(74,137)); G['`']=P((118,5),(252,0),(178,137),(0,142))
    G['ˆ']=P((0,0),(128,3),(187,58),(244,-2),(374,4),(256,142),(116,138)); G['ˇ']=P((116,0),(258,4),(374,140),(243,143),(186,84),(127,139),(0,142))
    G['˜']=P((0,26),(66,2),(150,48),(266,0),(388,82),(326,122),(240,76),(122,130))
    G['¨']=two(P((3,0),(136,4),(132,116),(0,112)),P((180,5),(312,0),(316,111),(184,117))); G['˙']=P((3,0),(146,5),(142,122),(0,118))
    G['¯']=P((0,5),(338,0),(333,88),(4,84)); G['˚']=settle(paper([(62,0),(146,3),(206,60),(204,124),(142,178),(60,175),(0,116),(3,56)],[(103,44),(138,92),(104,134),(68,88)]))
    G['˘']=P((26,40),(98,0),(262,3),(334,42),(356,142),(244,146),(216,92),(142,88),(114,143),(0,139)); a=G['´']; G['˝']=two(P((0,0),(120,5),(214,142),(62,137)),P((168,4),(288,0),(386,137),(232,142)))
    return G
def extra(H):
    """한글 칸에 앉는 그림 부호. 둥근 데 없이 곧은 가위질로만"""
    G={}; S=H.slit; pl=lambda *q:paper(list(q)); J=lambda *a:settle(orient(tidy(H.union(list(a))))); H.key='음표'
    def head(cx,cy,k=1):
        """기운 여덟모"""
        c,z=math.cos(math.radians(21)),math.sin(math.radians(21)); return paper([(cx+k*(x*c-y*z),cy+k*(x*z+y*c)) for x,y in((-96,-124),(88,-126),(186,-52),(188,48),(92,124),(-84,126),(-188,56),(-186,-44))])
    def note(x,y1,k=1.12,t=128): return [head(x-157*k,54,k),pl((x-t-3,70),(x,112*k+54),(x-3,y1+5),(x-t,y1-4))]
    G['♩']=J(*note(656,806))
    G['♪']=J(*note(560,806),pl((555,812),(792,560),(764,318),(690,476),(553,540)))
    a,b=404,884; t=118; k=1.0; up=lambda x:(x-a)*.12; y=up(b+t); G['♬']=J(*note(a,700,k,t),*[p.transform(1,0,0,1,0,54) for p in note(b,706,k,t)],pl((a-t-1,724),(b,724+y),(b-4,724+y-122),(a-t+3,602)),pl((a-t-1,602-S*1.25),(b,602-S*1.25+y),(b-3,602-S*1.25+y-112),(a-t+3,490-S*1.25)))
    G['♫']=J(*note(a,700,k,t),*[p.transform(1,0,0,1,0,54) for p in note(b,706,k,t)],pl((a-t-1,724),(b,724+y),(b-4,724+y-122),(a-t+3,602)))
    G['♭']=J(paper([(262,-96),(560,112),(716,262),(726,408),(606,500),(486,496),(396,446),(392,810),(266,803)],[(398,118),(520,226),(546,312),(490,350),(394,296)]))
    wave=lambda x,y,d,t=126:pl((x,y),(x+t,y+6),(x+t-d,y+128),(x+t+d*.62,y+268),(x+t-d*.3,y+408),(x-d*.3+2,y+401),(x+d*.62-3,y+264),(x-d,y+134))
    G['♨']=J(paper([(196,-98),(770,-104),(920,64),(938,312),(782,305),(764,146),(690,60),(276,64),(204,150),(192,310),(30,303),(48,70)]),wave(212,330,48),wave(424,338,46),wave(636,332,50))
    # ㎨: 글자가 넷이라 저절로 줄이면 ㎧보다 작아진다. 키는 ㎧에 맞추고 폭만 좁힌 뒤 가늘어진 줄기를 살찌운다
    from 채움 import thick
    L=latin(H); q=[]; x=0
    for c,kx,ky,y,d,g in(('m',.375,.8,0,7,8),('/',.31,.8,0,7,2),('s',.39,.8,0,7,12),('2',.29,.42,296,6,0)): p=thick(L[c][0].transform(kx,0,0,ky,0,y),d); b=p.bounds; q.append(p.transform(1,0,0,1,x-b[0],0)); x+=b[2]-b[0]+g
    G['㎨']=settle(orient(H.union(q)).transform(1,0,0,1,(966-x)/2,0)); H.key='음표'
    # 표시와 그림. 겹치는 조각은 틈 하나를 두르고 떨어진다
    minus=lambda a,b:op(a,b,PathOp.DIFFERENCE); sit=lambda p:settle(orient(tidy(p)))
    def swell(q,d):
        """여러모꼴의 변을 모두 d만큼 바깥으로(빼기면 안으로)"""
        q=q if area(q)>0 else q[::-1]; o=[]; n=len(q)
        for i in range(n): a,m,z=q[i-1],q[i],q[(i+1)%n]; u,w=unit((m[0]-a[0],m[1]-a[1])),unit((z[0]-m[0],z[1]-m[1])); o.append(meet((m[0]+u[1]*d,m[1]-u[0]*d),u,(m[0]+w[1]*d,m[1]-w[0]*d),w))
        return o
    # ㅿ: ㅅ의 다리가 밑변의 귀까지 한 번에 내려온다. ㅨ ㅬ ㅰ ㆃ도 이 그림으로 짠다
    G['ㅿ']=settle(paper([(887,-87),(896,88),(776,282),(621,589),(635,739),(383,741),(374,558),(164,218),(74,96),(69,-82),(396,-91)],[(622,150),(386,146),(503,372),(556,268)]))
    G['✓']=sit(pl((74,352),(196,462),(366,262),(816,782),(900,694),(368,22))); G['✔']=sit(pl((26,372),(206,520),(382,336),(858,824),(942,738),(404,-94)))
    k=[(232,408),(360,512),(496,372),(874,836),(958,756),(508,116)]; G['☑']=sit(H.union([minus(paper([(44,-78),(846,-90),(856,686),(34,694)],[(172,46),(176,574),(728,566),(724,40)]),paper(swell(k,S))),paper(k)]))
    top=[(22,436),(26,590),(182,776),(786,782),(940,600),(946,428),(734,420),(716,548),(254,542),(236,426)]; low=[(98,-96),(868,-104),(862,136),(700,392),(684,514),(288,510),(272,388),(106,130)]; eight=lambda cx,cy,r,t:[(cx+r*x,cy+r*y*t) for x,y in((-.42,-1),(.45,-.96),(1,-.38),(.95,.44),(.40,1),(-.46,.95),(-1,.36),(-.96,-.46))]
    G['☎']=sit(H.union([pl(*top),paper(low,eight(484,190,150,.96)),pl(*eight(486,190,74,.94))]))
    G['☏']=sit(H.union([paper(top,swell(top,-60)),paper(low,swell(low,-62)),pl(*eight(484,186,104,.98))]))
    G['✉']=sit(H.union([pl((66,716),(904,708),(486,330)),minus(pl((26,-8),(938,-16),(944,744),(20,752)),H.union([pl((14,790),(960,782),(960,708),(486,330-S*1.36),(14,716)),pl((14,-20),(80,-12),(344,232)),pl((952,-28),(884,-20),(626,226))]))]))
    hand=[(236,40),(588,28),(626,60),(620,140),(432,168),(660,190),(668,284),(446,312),(690,336),(934,346),(952,506),(612,524),(486,704),(352,692),(372,574),(230,640)]; cuff=[(28,36),(236-S,40),(230-S,646),(34,652)]
    G['☞']=sit(H.union([pl(*hand),pl(*cuff)])); m_=lambda q,d:[(966-x+d*((i*7)%5-2),y+d*((i*3)%5-2)) for i,(x,y) in enumerate(q)][::-1]; G['☜']=sit(H.union([pl(*m_(hand,2)),pl(*m_(cuff,1))]))
    return G
if __name__=='__main__':
    H=Cut(); proof(H,[(330,'가위로 오린'),(330,'종이 색종이'),(330,'뺑 흙 쐐 를'),(120,'다람쥐 헌 쳇바퀴에 타고파 흙값'),(56,'나는 오늘도 새로운 글꼴을 만들었다 활자의 회색조가 고르지')],TMP+'/f2.png')
