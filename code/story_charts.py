"""The illustrated charts in the report: tanker, map, barrels, closing gap, choices, months, river, and price pairs."""
import json, glob, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon, Rectangle, PathPatch, Circle, FancyBboxPatch
from matplotlib.path import Path
import pandas as pd
from pathlib import Path as File
R=str(File(__file__).resolve().parent.parent)+'/'
for f in glob.glob('/usr/share/texmf/fonts/opentype/public/lm/lmroman*10-regular.otf'): fm.fontManager.addfont(f)
FR,IN,LE,INK,MU='#2F5D4A','#D9C296','#B5474A','#1F1F1F','#6B6B6B'
plt.rcParams.update({'font.family':'LM Roman 10','font.size':13.5,'text.color':INK,'axes.unicode_minus':False})
B=dict(fontfamily='LM Roman Demi 10')
def new(t,w=9,h=6,fs=17.5):
    fig,ax=plt.subplots(figsize=(w,h)); ax.set_title(t,fontsize=fs,pad=15,**B); ax.axis('off'); return fig,ax
def out(fig,n):
    from matplotlib.transforms import Bbox      # crop evenly about the plot, so centring the file centres the plot
    fig.canvas.draw(); t=fig.get_tightbbox(); a=fig.axes[0].get_position(); m=(a.x0+a.x1)/2*fig.get_figwidth(); h=max(m-t.x0,t.x1-m)+.03; bb=Bbox([[m-h,t.y0-.05],[m+h,t.y1+.05]])
    fig.savefig(R+f'report/figs/{n}.pdf',bbox_inches=bb,metadata={'CreationDate':None}); plt.close(fig)

def tanker():
    "66 containers of $1m: 34.5 x 1.914m barrels = $66m; freight 22, insurance and delay 14, left 30."
    fig,ax=new("What Iraq's $66 million discount could pay for",9,5)
    cols=[FR]*22+[IN]*14+[LE]*30; k=0
    for c in range(17):
        for r in range(4):
            if c==16 and r<2: continue        # 16*4+2 = 66
            ax.add_patch(FancyBboxPatch((c+.09,r+.09),.82,.82,boxstyle='round,pad=0,rounding_size=.12',fc=cols[k],ec='none')); k+=1
    assert k==66
    ax.add_patch(Polygon([(-3.62,-.25),(-3.2,4.3),(-3.0,4.3),(-3.0,4.3),(-.25,4.3),(-.25,-.25)],fc='#3A3A3A'))
    ax.add_patch(Polygon([(-3.6,-.02),(16.2,.02),(17.1,1.95),(18.3,4.3),(19.0,4.3),(17.0,-.75),(-3.65,-.75)],fc='#3A3A3A'))
    ax.add_patch(Rectangle((-2.9,4.3),2.2,2.0,fc='#8A8A8A')); ax.add_patch(Rectangle((-2.5,6.3),.7,.9,fc=LE))
    for i in range(4): ax.add_patch(Rectangle((-2.7+.5*i,5.5),.3,.35,fc='white'))
    ax.plot([-4.6,20],[-.05,-.05],color='none')
    x=np.linspace(-5,20,400); ax.fill_between(x,-1.7,-.55+.1*np.sin(x*2.4),color='#DCE6EA',lw=0,zorder=3)
    for a,b,t,c in ((0,5.5,'Extra freight\n$22 million',FR),(5.5,9,'Insurance\nand delay\n$14 million','#8A6F35'),(9,17,'Left for the trader\n$30 million',LE)):
        ax.plot([a+.15,b-.15],[4.55]*2,color=c,lw=2.5); ax.text((a+b)/2,4.8,t,ha='center',va='bottom',color=c,fontsize=13,**B)
    ax.text(7.5,-2.15,'One square is $1 million on a cargo of 1.9 million barrels',ha='center',va='top',color=MU)
    ax.set_xlim(-5,20); ax.set_ylim(-3,7.6); ax.set_aspect('equal'); out(fig,'fig_tanker')

def barrels():
    fig,ax=new("Same barrel, six sets of terms",10.6,5.4)
    D=[('One ship\npremium',11.6,7.5,15.5,34.5),('War cover on\nthe cargo too',11.6,13.4,9.5,34.5),('Two ship\npremiums',11.6,14.3,8.6,34.5),('Ten more\ndays waiting',11.6,14.0,9,34.5),('Priced one\nmonth apart',11.6,7.5,10,28.9),('Prices of\n23 October',16.8,8.0,-.3,24.5)]
    w=.36; H=34.5
    def shape(x):   # barrel with slightly bulging sides
        y=np.linspace(0,H,60); b=w*(1+.13*np.sin(np.pi*y/H)); return np.r_[np.c_[x-b,y],np.c_[x+b,y][::-1]]
    for i,(l,f,n,m,g) in enumerate(D):
        P=Polygon(shape(i),fc='#F1F1EF',ec='none'); ax.add_patch(P); y=0; lv=max(m,0)
        for v,c in ((f,FR),(n,IN),(lv,LE)):
            r=Rectangle((i-.5,y),1,v,fc=c,ec='white',lw=1.5); ax.add_patch(r); r.set_clip_path(P); 
            if v>1: ax.text(i,y+v/2,f'{v:g}',ha='center',va='center',color=INK if c==IN else 'white',fontsize=13)
            y+=v
        if g<34: ax.text(i,(y+H)/2,'smaller\ngap',ha='center',va='center',color=MU,fontsize=12)
        s=shape(i); ax.add_patch(Polygon(s,fill=False,ec=INK,lw=2))
        ax.text(i,H+1.3,(f'${m:g} left' if m%1 else f'About ${m:g}') if m>0 else f'${-m:g} loss',ha='center',color=LE,fontsize=15,**B); ax.text(i,-1.3,l,ha='center',va='top')
    for j,(t,c) in enumerate((('Extra freight',FR),('Insurance and delay',IN),('Left for the trader',LE))):
        X=(.85,2.0,3.5)[j]; ax.add_patch(Rectangle((X,-10.3),.13,1.5,fc=c)); ax.text(X+.18,-9.6,t,va='center',fontsize=13)
    ax.set_xlim(-.55,5.55); ax.set_ylim(-11,38); out(fig,'fig_barrels')

def river():
    fig,ax=new("Where the average gap could go, July to January",10,4.6)
    def band(x0,x1,a0,b0,a1,b1,c):
        t=np.linspace(0,1,80); s=t*t*(3-2*t); x=x0+(x1-x0)*t+(0 if a0!=a1 else .02*t); ax.fill_between(x,a0+(a1-a0)*s,b0+(b1-b0)*s,color=c,lw=0)
    f,n,m=11.56,6.82,3.18; T=f+n+m
    ax.add_patch(Rectangle((0,0),.28,T,fc=INK)); ax.text(-.1,T/2,"Average\nprice gap\n$21.6",ha='right',va='center',fontsize=15,**B)
    band(.28,5,0,m,0,m,LE); band(.28,2.6,m,m+n,m,m+n,IN); band(.28,1.9,m+n,T,m+n,T,FR)
    band(1.9,5,m+n,T,17,17+f,FR); band(2.6,5,m,m+n,6.8,6.8+n,IN)
    for y,h,t,v,c in ((17,f,'Extra freight','$11.6',FR),(6.8,n,'Insurance and delay','$6.8','#8A6F35'),(0,m,'Left for the trader','$3.2',LE)):
        ax.text(5.12,y+h/2+.1,f'{v}\n',ha='left',va='center',fontsize=15,color=c,linespacing=1.1,**B); ax.text(5.12,y+h/2-.75,t,ha='left',va='center')
    ax.set_xlim(-1.2,7.1); ax.set_ylim(-1,29.5); out(fig,'fig_river')

def jaws():
    fig,ax=plt.subplots(figsize=(9,5.6)); ax.set_title('How October’s margin disappeared in 24 days',fontsize=17.5,pad=15,**B)
    d=[0,17,24]; g=[34.5,30,24.5]; c=[19.0,22.3,24.8]
    X=np.linspace(0,24,500); Gx=np.interp(X,d,g); Cx=np.interp(X,d,c)
    ax.fill_between(X,Cx,Gx,where=Gx>=Cx,color=LE,alpha=.22,lw=0); ax.plot(d,g,'-o',color=INK,lw=3,ms=9); ax.plot(d,c,'-o',color=FR,lw=3,ms=9)
    for x,a,b,t in ((0,34.5,19.0,'$15.5 left'),(17,30,22.3,'$7.7')):
        ax.annotate('',(x+.3,a-.6),(x+.3,b+.6),arrowprops=dict(arrowstyle='<->',color=LE,lw=1.8)); ax.text(x+.65 if x<5 else x-.1,(a+b)/2,t,color=LE,fontsize=15,va='center',ha='left' if x<5 else 'right',**B)
    ax.text(24.5,24.65,'Nothing\nleft',color=LE,fontsize=15,va='center',**B)
    ax.text(7.6,33.8,'Price gap across the strait',**B); ax.text(7.6,18.6,'Freight, insurance, and delay',color=FR,**B)
    ax.set_xticks(d,['29 September','16 October','23 October']); ax.set_ylabel('$ a barrel'); ax.set_ylim(14,37); ax.set_xlim(-1,28)
    ax.spines[['top','right']].set_visible(False); ax.tick_params(length=0); ax.grid(axis='y',color='#E6E6E6'); ax.set_axisbelow(True); out(fig,'fig_closing')

def tree():
    fig,ax=new('Three contract terms, eight outcomes',10,6)
    base,cargo,ship,month=15.49,5.96,6.89,5.61
    N=lambda x,y,v,big=False,r=1: (ax.scatter([x],[y],s=1400 if big else 820,color=LE if v>0.5 else '#4A4A4A',zorder=3), ax.text(x,y,f'{v:.{r}f}'.replace('-','−'),color='white',ha='center',va='center',zorder=4,fontsize=12,**B))
    L=lambda x0,y0,x1,y1: ax.add_patch(PathPatch(Path([(x0,y0),((x0+x1)/2,y0),((x0+x1)/2,y1),(x1,y1)],[1,4,4,4]),fill=False,ec='#BDBDBD',lw=3))
    N(0,3.5,base,True)
    for i in (0,1):
        y1=5.5-4*i; v1=base-cargo*i; L(0,3.5,1,y1); N(1,y1,v1); ax.text(.5,[5.05,1.95][i],['No','Yes'][i],ha='center',va='center',color=MU,bbox=dict(fc='white',ec='none',pad=1))
        for j in (0,1):
            y2=y1+1-2*j; v2=v1-ship*j; L(1,y1,2,y2); N(2,y2,v2)
            for k in (0,1):
                y3=y2+.5-k; v3=v2-month*k; L(2,y2,3,y3); N(3,y3,v3,r=1-k)
    for x,t in ((1,'War cover on\nthe cargo?'),(2,'Second ship\npremium?'),(3,'Priced one\nmonth apart?')): ax.text(x,8.05,t,ha='center',va='center',**B)
    ax.text(0,4.45,'Starting\npoint',ha='center',va='bottom'); ax.text(3.28,7,'no',va='center',color=MU); ax.text(3.28,6,'yes',va='center',color=MU)
    ax.text(1.5,-.95,'$ a barrel left. Upper branch is no, lower branch is yes. The dark circle is a loss.',ha='center',color=MU,fontsize=13)
    ax.set_xlim(-.35,3.5); ax.set_ylim(-1.2,8.5); out(fig,'fig_choices')

def geo():
    T=json.load(open(R+'geo/countries-10m.json')); s,t=T['transform']['scale'],T['transform']['translate']
    A=[np.cumsum(np.array(a),0)*s+t for a in T['arcs']]
    ring=lambda r: np.vstack([A[i] if i>=0 else A[~i][::-1] for i in r])
    for g in T['objects']['countries']['geometries']:
        for p in ([g['arcs']] if g['type']=='Polygon' else g.get('arcs',[])):
            q=ring(p[0])
            if q[:,0].max()>45 and q[:,0].min()<63 and q[:,1].max()>21 and q[:,1].min()<33: yield g['properties']['name'],q
def strait():
    fig,ax=plt.subplots(figsize=(10,6.6)); ax.set_title('One strait, a $34.5 price gap',fontsize=17.5,pad=15,**B); ax.set_facecolor('#DCE6EA')
    for n,q in geo(): ax.add_patch(Polygon(q,fc='#C9D3C4' if n=='Iraq' else '#F3F0E8',ec='#B9B4A6',lw=.7))
    P=np.array([(48.85,29.65),(49.6,28.9),(50.9,27.7),(52.3,26.6),(53.9,25.9),(55.3,26.05),(56.1,26.45),(56.55,26.5),(56.75,26.1),(57.0,25.5),(57.6,25.0)])
    from numpy import interp; k=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.linspace(0,k[-1],300); x,y=interp(u,k,P[:,0]),interp(u,k,P[:,1])
    ker=np.ones(25)/25; xs=np.convolve(np.pad(x,12,'edge'),ker,'valid'); ys=np.convolve(np.pad(y,12,'edge'),ker,'valid')
    ax.plot(xs,ys,color=LE,lw=3.5,ls=(0,(2.5,1.1)),zorder=3)
    for px,py in ((P[0]),(P[-1])): ax.scatter([px],[py],s=130,color=LE,ec='white',lw=1.5,zorder=5)
    bx=dict(boxstyle='round,pad=.45',fc='white',ec=INK,lw=1.2)
    ax.annotate('Inside: $34.5 below\nthe benchmark',P[0],(49.9,31.2),ha='left',va='center',fontsize=14,bbox=bx,arrowprops=dict(arrowstyle='-',color=INK),zorder=6,**B)
    ax.annotate('Outside: near\nthe benchmark',P[-1],(58.3,23.55),ha='left',va='center',fontsize=14,bbox=bx,arrowprops=dict(arrowstyle='-',color=INK),zorder=6,**B)
    ax.annotate('Strait of\nHormuz',(56.45,26.6),(57.6,28.0),ha='left',va='center',fontsize=13,arrowprops=dict(arrowstyle='-',color=INK),zorder=6)
    ax.text(47.15,30.85,'Basrah',ha='center',fontsize=12); ax.scatter([47.8],[30.5],s=22,color=INK,zorder=5)
    for t,a,b in (('IRAQ',46.1,31.7),('IRAN',55.3,30.6),('SAUDI ARABIA',47.6,25.6),('UAE',54.4,23.75),('OMAN',57.0,22.4)): ax.text(a,b,t,ha='center',color='#8B8675',fontsize=12)
    ax.text(48.0,22.95,'Cost of getting out, $ a barrel',fontsize=13,ha='left',zorder=6,**B)
    x0=45.7; sc=7.7/34.5
    ax.add_patch(Rectangle((45.4,21.25),8.3,2.35,fc='white',ec=INK,lw=1.2,zorder=5)); ax.texts[-1].set_position((45.7,23.08))
    for v,c,l in ((11.6,FR,'Freight\n11.6'),(7.5,IN,'Insurance,\ndelay 7.5'),(15.4,LE,'Left\n15.5')):
        ax.add_patch(Rectangle((x0,22.35),v*sc,.5,fc=c,zorder=6)); ax.text(x0+v*sc/2,21.82,l,ha='center',va='center',fontsize=12,zorder=6); x0+=v*sc
    ax.texts[-4].set_text('Where it could go, $ a barrel')
    ax.set_xlim(45,62); ax.set_ylim(21,32.4); ax.set_aspect(1/np.cos(np.radians(27))); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    out(fig,'fig_map')
def months():
    """One barrel a month, as tall as the price gap. Costs above the lid are a shortfall."""
    G=pd.read_csv(R+'results/months.csv',index_col='load')
    rows=[(l,G.loc[k]) for l,k in zip(('July','August','September','October','November','December','January'),sorted(k for k in G.index if k>='2026-07'))]
    fig,ax=new('What each month left in the barrel',11,5.6); w=.36
    for i,(l,g) in enumerate(rows):
        d=1; H=g.gap; f=g.freight; n=g.insurance+g.delay; y=np.linspace(0,H,60); b=w*(1+.13*np.sin(np.pi*y/H)); S=np.r_[np.c_[i-b,y],np.c_[i+b,y][::-1]]
        P=Polygon(S,fc='#F1F1EF',ec='none'); ax.add_patch(P); y0=0
        for v,c in ((f,FR),(n,IN),(max(H-f-n,0),LE)):
            q=Rectangle((i-.5,y0),1,v,fc=c,ec='white',lw=1.5); ax.add_patch(q); q.set_clip_path(P); lo,hi=y0,min(y0+v,H)
            if hi-lo>2: ax.text(i,(lo+hi)/2,f'{v+.006:.{d}f}',ha='center',va='center',color=INK if c==IN else 'white')
            y0+=v
        ax.add_patch(Polygon(S,fill=False,ec=INK,lw=2)); left=g.left; top=H
        if left<0: ax.add_patch(Rectangle((i-w,H+.35),2*w,-left,fc=IN,ec=INK,lw=1.3,ls=(0,(4,2)))); ax.text(i,H+.35-left/2,'over',ha='center',va='center',fontsize=12.5); top=H-left+.35
        ax.text(i,top+.9,(f'${left:.{d}f} left' if left>=0 else f'${-left:.{d}f} short'),ha='center',color=LE,fontsize=15,**B); ax.text(i,-1.1,f'{l}',ha='center',va='top')
    for j,(t,c) in enumerate((('Extra freight',FR),('Insurance and delay',IN),('Left for the trader',LE))):
        X=(1.2,2.5,4.2)[j]; ax.add_patch(Rectangle((X,-8.6),.13,1.5,fc=c)); ax.text(X+.18,-7.9,t,va='center',fontsize=13)
    ax.set_xlim(-.55,6.55); ax.set_ylim(-9.2,38.5); out(fig,'fig_months')

def pairs():
    "Price inside and outside. September is the average of its three loading windows."
    o=pd.read_csv(R+'private/offers.csv'); sep=o[o.announced=='2026-09-02'][['inside','outside']].mean()
    fig,ax=plt.subplots(figsize=(10.4,5.2)); ax.set_title('The same crude, either side of the strait',fontsize=17.5,pad=15,**B)
    ax.axvspan(.4,.6,color='#DCE6EA',lw=0); ax.text(.5,-37.6,'Strait of\nHormuz',ha='center',va='bottom',color='#4F6B76',fontsize=13)
    for t,a,b,g,c in (('Qatar, late Aug',-15,6.5,'21 to 22',LE),('Basrah Medium, Sep',sep.inside,sep.outside,'18 to 19','#5B7F95'),('Basrah Medium, Dec',-29.2,-8,'21.2','#8A6F35'),('Basrah Heavy, Dec',-33,-13,'20',INK)):
        ax.plot([0,1],[a,b],'-o',color=c,lw=3,ms=11); ax.text(1.04,b+{'21 to 22':1.1,'18 to 19':-.9}.get(g,0),f"{t}\n{'at least ' if g=='18 to 19' else ''}${g}",color=c,va='center',linespacing=1.05,fontsize=12.5,**B)
    ax.axhline(0,color=MU,lw=1); ax.set_xticks([0,1],['Inside','Outside'],fontsize=15); ax.set_xlim(-.12,1.03); ax.set_ylim(-38,11); ax.set_ylabel('$ a barrel against the benchmark'); ax.tick_params(length=0)
    ax.spines[['top','right','bottom']].set_visible(False); ax.grid(axis='y',color='#E6E6E6'); ax.set_axisbelow(True); fig.subplots_adjust(left=.27,right=.73); out(fig,'fig_pairs')
def cover():
    """The October discount drawn as lines leaving Basrah, one for every 50 cents a barrel: 23 for freight, 15 for insurance and delay, 31 left (11.5, 7.5, 15.5)."""
    fig,ax=plt.subplots(figsize=(10,6.3)); ax.set_title("Where Iraq's $34.5 discount could go",fontsize=20,pad=15,**B); ax.set_facecolor('#E3ECEF')
    for n,q in geo(): ax.add_patch(Polygon(q,fc='#F3F0E8',ec='#D5D0C2',lw=.7))
    SA='#C39A45'; NF,NL,NI=23,31,15; gap=.026
    def ribbon(P,W,O,c,shift):      # centre path, width at each point, line offsets in units of the spacing
        P=np.array(P,float); k=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.linspace(0,k[-1],400)
        g=np.hanning(103)[1:-1]; g/=g.sum()
        x,y,w,sh=(np.convolve(np.pad(np.interp(u,k,z),50,'reflect',reflect_type='odd'),g,'valid') for z in (P[:,0],P[:,1],W,shift))
        dx,dy=np.gradient(x),np.gradient(y); n=np.hypot(dx,dy)
        for o in O: ax.plot(x-dy/n*gap*(o*w+sh),y+dx/n*gap*(o*w+sh),color=c,lw=.7,zorder=3,solid_capstyle='round')
    c0=[(48.85,29.65),(49.75,28.75),(50.9,27.65),(52.2,26.6)]; o=lambda n: np.arange(n)-(n-1)/2
    up,dn=(NL+NF)/2+1,-(NL+NI)/2-1
    ribbon(c0+[(53.6,25.95),(55.2,26.05),(56.35,26.55),(56.75,26.0),(57.3,25.2),(58.5,24.6)],[0,.8,1,1,1,.95,.8,.85,.9,0],o(NL),LE,[0]*10)
    ribbon(c0+[(53.6,26.2),(54.9,26.9),(55.7,28.3),(55.8,30.2)],[0,.8,1,1,1,1,1,1],o(NF),FR,[0,up*.8,up,up,up,up*.6,up*.2,0])
    ribbon(c0+[(52.7,25.5),(52.7,24.4),(51.6,23.1)],[0,.8,1,1,1,1,1],o(NI),SA,[0,dn*.8,dn,dn,dn*.5,0,0])
    for (px,py),c in (((48.85,29.65),INK),((58.5,24.6),LE)): ax.scatter([px],[py],s=150,color=c,ec='white',lw=1.6,zorder=5)
    def lab(t,xy,at,c): ax.annotate(t,xy or at,at,ha='center',va='center',fontsize=15,color=c,linespacing=1.25,bbox=dict(boxstyle='round,pad=.45',fc='white',ec=INK,lw=1.2),arrowprops=dict(arrowstyle='-',color=INK,lw=1.2) if xy else None,zorder=6,**B)
    lab("Iraq's discount\n\\$34.5 a barrel",(48.85,29.65),(48.3,31.15),INK); lab('Extra freight\nabout \\$12',None,(55.8,30.4),FR)
    lab('Insurance and delay\nabout \\$7',None,(51.0,23.1),'#8A6F35'); lab('Left for the trader\nabout \\$15',(58.5,24.6),(59.3,22.9),LE)
    ax.annotate('Strait of\nHormuz',(56.5,26.55),(58.6,27.6),ha='center',va='center',fontsize=13.5,arrowprops=dict(arrowstyle='-',color=INK),zorder=6)
    ax.set_xlim(46.2,61.8); ax.set_ylim(22,32); ax.set_aspect(1/np.cos(np.radians(27))); ax.set_xticks([]); ax.set_yticks([])
    for z in ax.spines.values(): z.set_visible(False)
    ax.text(.5,-.035,'One October offer at estimated costs. Each line is 50 cents a barrel, and the branches\nshow amounts, not places. Changing one term leaves the trader \\$0 to \\$19.',transform=ax.transAxes,ha='center',va='top',fontsize=13,linespacing=1.3)
    out(fig,'fig_cover')
if __name__=='__main__':
    for f in (cover,tanker,strait,barrels,jaws,tree,months,river,pairs): f()
