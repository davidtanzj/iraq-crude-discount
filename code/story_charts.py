"""The illustrated charts in the report: cover, oil and ship, freight test, map, months, and price pairs."""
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
    for j,(t,c) in enumerate((('Extra freight',FR),('Insurance and delay',IN),('Left in the oil',LE))):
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
from matplotlib.colors import LinearSegmentedColormap as LC
def grad(ax,poly,c0,c1,vertical=False,z=1):
    P=Polygon(poly,fc='none',ec='none'); ax.add_patch(P); a,b=poly.min(0),poly.max(0); g=np.linspace(0,1,500)
    im=ax.imshow(g[:,None] if vertical else g[None],extent=(a[0],b[0],a[1],b[1]),origin='lower',aspect='auto',cmap=LC.from_list('g',[c0,c1]),zorder=z,interpolation='bicubic'); im.set_clip_path(P)
def smooth(y,n=400):
    "Monotone cubic through the monthly values, so the curve never passes beyond them."
    x=np.arange(len(y)); h=np.diff(y); m=np.zeros(len(y)); m[1:-1]=[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(h[:-1],h[1:])]; m[0],m[-1]=h[0],h[-1]
    X=np.linspace(0,len(y)-1,n); i=np.minimum(X.astype(int),len(y)-2); t=X-i
    return X,(2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*m[i]+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*m[i+1]
def cover():
    "The main finding month by month: ship above, oil below, and the oil under the line where it loses money."
    M=pd.read_csv(R+'results/oil_or_ship.csv',index_col='load'); mon=['Jul','Aug','Sep','Oct','Nov','Dec','Jan']
    fig,ax=plt.subplots(figsize=(9.6,5.8)); ax.axis('off'); ax.set_title('Month by month, the ship carried the margin',fontsize=18,pad=14,**B)
    o,s=M.oil.values.astype(float),M.ship.values.astype(float); X,O=smooth(o); _,S=smooth(s); base=np.maximum(O,0); top=np.maximum(smooth(np.maximum(o,0)+s)[1],base)
    ax.add_patch(Rectangle((-.0,-13),6,13,fc='#E4ECEF',zorder=0))
    grad(ax,np.r_[np.c_[X,top],np.c_[X,base][::-1]],'#A9C6B8',FR,True,2); up=np.r_[np.c_[X,base],np.c_[X,0*X][::-1]]; grad(ax,up,'#C96A66',LE,True,2)
    lo=np.r_[np.c_[X,0*X],np.c_[X,np.minimum(O,0)][::-1]]; grad(ax,lo,LE,'#D58F8B',True,2)
    for k in np.linspace(.12,.88,7): ax.plot(X,base+(top-base)*k,color='white',lw=.5,alpha=.35,zorder=3)
    ax.plot([0,6],[0,0],color=INK,lw=1.3,zorder=4)
    for i in range(7):
        ax.text(i,-15.2,mon[i],ha='center',fontsize=13.5); b=max(o[i],0)
        ax.plot([i,i],[b,b+s[i]],color='white',lw=.9,alpha=.7,zorder=3); ax.text(i-(.13 if i in(1,2) else 0),b+s[i]+1.4,f'{s[i]:.0f}',ha='center',fontsize=15,color=FR,zorder=5,**B); ax.text(i,-1 if o[i]>0 else o[i]-1,f'{o[i]:.0f}'.replace('-','\u2212'),ha='center',va='top',fontsize=14,color=LE,zorder=5,**B)
    ax.text(3.5,29,'The ship',color='white',fontsize=18,ha='center',va='center',zorder=5,**B); ax.text(3.28,5.2,'The oil',color='white',fontsize=17,ha='center',va='center',zorder=5,**B)
    ax.text(3,-19.2,'Estimated margin for a trader who already had a ship, \\$ a barrel',ha='center',fontsize=13)
    ax.set_xlim(-.3,6.3); ax.set_ylim(-20.5,54); out(fig,'fig_cover')
def boat(ax,x,y,c,s=1.0,kx=1.0,z=6):
    "Small tanker silhouette, bow to the right, centred on x and standing on y. kx corrects for unequal axis scales."
    h=np.array([(-1,.36),(1.06,.36),(1.16,.46),(.86,0),(-.86,0)]); b=np.array([(-.82,.36),(-.82,.86),(-.42,.86),(-.42,.36)]); f=np.array([(-.7,.86),(-.7,1.1),(-.56,1.1),(-.56,.86)])
    for p in (h,b,f): ax.add_patch(Polygon(np.c_[x+p[:,0]*s*kx,y+p[:,1]*s],fc=c,ec='none',zorder=z))
def clean(ax): ax.spines[['top','right','left','bottom']].set_visible(False); ax.tick_params(length=0)
def oil_ship():
    "One ship a month. Hull height is the ship's part, the red cargo is the oil's part, and a red weight below the water is a loss on the oil."
    M=pd.read_csv(R+'results/oil_or_ship.csv',index_col='load'); fig,ax=plt.subplots(figsize=(11,6)); ax.set_title('Ship and oil, month by month',fontsize=17.5,pad=12,**B); ax.axis('off')
    X=np.linspace(-.6,6.6,800)
    for i,(k,r) in enumerate(M.iterrows()):
        s,o=r.ship,r.oil; H=np.array([(i-.33,0),(i-.41,s),(i+.43,s),(i+.47,s+.9),(i+.31,0)]); ax.add_patch(Polygon(H,fc=FR,ec='none',zorder=3))
        ax.text(i,s/2+.3,f'{s:.0f}',ha='center',va='center',color='white',fontsize=17,zorder=8,**B)
        if o>0:
            ax.add_patch(Rectangle((i-.16,s+.35),.5,o,fc=LE,ec='none',zorder=3)); top=s+max(o,3.2)+.35
            ax.text(i+.09,s+.35+o/2,f'{o:.0f}',ha='center',va='center',color='white',fontsize=15 if o>3 else 1,zorder=8,**B) if o>3 else ax.text(i+.38,s+.35+o/2+.5,f'{o:.0f}',ha='left',va='center',color=LE,fontsize=15,**B)
        else:
            ax.plot([i,i],[0,-3.2],color=LE,lw=2,zorder=7); ax.add_patch(Polygon([(i-.15,-3.2),(i+.15,-3.2),(i+.25,-3.2+o),(i-.25,-3.2+o)],fc=LE,ec='none',zorder=7)); ax.text(i,-3.2+o/2,f'\u2212{-o:.0f}',ha='center',va='center',color='white',fontsize=14.5,zorder=8,**B)
        ax.add_patch(Rectangle((i-.38,s),.13,3.4,fc=INK,ec='none',zorder=2)); ax.text(i,-15.6,['July','August','September','October','November','December','January'][i],ha='center',fontsize=14)
    for d,a,c,z in ((.9,.3,'#C9D9DF',5),(.1,.3,'#AFC6CE',6)): ax.fill_between(X,d+a*np.sin(X*17+d*4),-13,color=c,lw=0,zorder=z if d<.5 else 4,alpha=.75)
    for x,t,c in ((-.45,'The ship',FR),(.55,'The oil',LE)): ax.add_patch(Rectangle((x,46),.1,2,fc=c)); ax.text(x+.16,47,t,va='center',fontsize=14.5)
    ax.set_xlim(-.6,6.6); ax.set_ylim(-17,52); out(fig,'fig_oilship')
def freight_test():
    "Ship and oil as the true freight rate falls. Both are straight lines in the share of the published rate, so two rows fix them."
    F=pd.read_csv(R+'results/freight_test.csv',index_col=0); a,b=F.iloc[0],F.iloc[2]; L=lambda c,x: b[c]+(a[c]-b[c])*(x-50)/50
    fig,ax=plt.subplots(figsize=(9.6,5.6)); ax.set_title('Where the ship stops winning',fontsize=17.5,pad=16,**B); x=np.linspace(100,20,400); s,o=L('ship',x),L('oil',x); cr=50-50*(b.ship-b.oil)/((a.ship-b.ship)-(a.oil-b.oil))
    ax.fill_between(x,s,o,where=x>=cr,color=FR,alpha=.22,lw=0); ax.fill_between(x,s,o,where=x<=cr,color=LE,alpha=.22,lw=0)
    ax.plot(x,s,color=FR,lw=4,solid_capstyle='round'); ax.plot(x,o,color=LE,lw=4,solid_capstyle='round')
    for v,t in ((50,"Frontline's\nchief executive"),(100/3,'Chi and\nEwald')):
        ax.plot([v,v],[0,15.6],color=INK,lw=1.2,ls=(0,(3,2.5)),zorder=1); ax.text(v,16.1,t,ha='center',va='bottom',fontsize=12.5,linespacing=1.15)
        for c,k in ((FR,'ship'),(LE,'oil')): ax.plot(v,L(k,v),'o',ms=9,color=c,mec='white',mew=1.5,zorder=5)
    ax.plot(cr,L('oil',cr),'o',ms=13,color='white',mec=INK,mew=2.2,zorder=6); ax.annotate(f'Equal at\n{cr:.0f}%',(cr,L('oil',cr)-.5),(41.6,2.4),ha='center',fontsize=13.5,arrowprops=dict(arrowstyle='-',color=INK),zorder=6,**B)
    ax.text(99,24,f'The ship, {a.ship:.1f}',color=FR,fontsize=15.5,ha='left',va='bottom',**B); ax.text(99,a.oil-.9,f'The oil, {a.oil:.1f}',color=LE,fontsize=15.5,ha='left',va='top',**B)
    ax.text(80,11.3,'Ship ahead',color=FR,fontsize=15,ha='center',va='center'); ax.text(24.5,7.9,'Oil ahead',color=LE,fontsize=13,ha='center',va='center')
    ax.set_xlim(101,20); ax.set_ylim(0,26.5); ax.set_xticks([100,80,60,40,20],['100%','80%','60%','40%','20%']); ax.tick_params(axis='x',pad=10); ax.set_xlabel('What ships really earned, as a share of the published rate',labelpad=8); ax.set_ylabel('$ a barrel'); clean(ax); ax.grid(axis='y',color='#EEEEEE'); ax.set_axisbelow(True); out(fig,'fig_freighttest')
def bridges():
    "The water is as wide as the cost of crossing at the middle insurance quote, and the bridge is as long as the price gap."
    G=pd.read_csv(R+'results/gap_against_cost.csv'); N=['Qatar,\nlate August','Iraq,\nSeptember','Iraq, December\n(costs to 2 Dec)','Iraq, December\n(costs on 15 Dec)']
    fig,ax=plt.subplots(figsize=(10.4,6.6)); ax.axis('off'); ax.set_title('Was the price gap long enough to bridge the strait?',fontsize=17.5,pad=12,**B)
    for i,r in enumerate(G.itertuples()):
        y=(3-i)*2; c=r.cost_middle; g=(r.gap_low+r.gap_high)/2; X=np.linspace(0,c,300); ax.fill_between(X,y-.25+.05*np.sin(X*3),y-.8,color='#AFC6CE',lw=0)
        ax.add_patch(Polygon([(-2.2,y),(0,y),(.5,y-.8),(-2.2,y-.8)],fc='#C9BFA3')); ax.add_patch(Polygon([(c,y),(36,y),(36,y-.8),(c-.5,y-.8)],fc='#E3DBC5')); col=FR if g>=c-.3 else LE; a=np.linspace(0,g,200)
        ax.add_patch(Rectangle((0,y),g,.13,fc=col,zorder=4)); n=5
        for k in range(n): x0,x1=g*k/n,g*(k+1)/n; q=np.linspace(x0,x1,30); ax.plot(q,y+.13+.42*np.sin(np.pi*(q-x0)/(x1-x0)),color=col,lw=2.2,zorder=4)
        for k in range(1,n): ax.plot([g*k/n]*2,[y-.62,y],color=col,lw=3,zorder=3) if g*k/n<c else None
        ax.text(g*.5,y-.56,f'cost {c:.0f}',ha='center',va='center',fontsize=13,zorder=6); ax.text(g/2,y+.68,f'price gap {"at least " if i==1 else ""}{r.gap_low:.0f} to {r.gap_high:.0f}',ha='center',fontsize=13.5,color=col,zorder=6,**B)
        if g<c-.3: ax.annotate('',(c,y+.07),(g,y+.07),arrowprops=dict(arrowstyle='<->',color=LE,lw=1.4,ls='--')) if c-g>2 else None; ax.text(c+.6,y+.17,f'{c-g:.0f} short' if c-g>1.5 else 'just short',color=LE,fontsize=13,**B)
        else: ax.text(36,y+.17,'reaches across',color=FR,fontsize=13,ha='right',**B)
        ax.text(-2.6,y-.3,N[i],ha='right',va='center',fontsize=13)
    ax.set_xlim(-9,36.3); ax.set_ylim(-1,7.2); out(fig,'fig_gapcost')
def deal_ships():
    "Ship deals against the published extra for loading inside. June's three deals are one rounded range, because two of the rates are licensed, set against the average published difference on their dates (4.4)."
    D=pd.read_csv(R+'results/ship_deals.csv',parse_dates=['date']); D=D[D.date>='2026-07-01']; fig,ax=plt.subplots(figsize=(10.4,6)); ax.set_title('Nine reported ship deals',fontsize=17.5,pad=14,**B)
    top=len(D); SF='#8FB3A2'; ax.add_patch(Rectangle((-5,-.7),24,top+1.45,fc='#EAF0F2',ec='none',zorder=0)); ax.plot([0,0],[-.7,top+.75],color='white',lw=2,zorder=1)
    rows=[(top,'June, three deals',4,7,4.4,True)]+[(top-1-i,f"{r.date.strftime('%-d %b')}, {r.ship}",(r.extra_low+r.extra_high)/2,None,r.published,r.loaded_inside) for i,r in enumerate(D.itertuples())]
    for y,l,e,e2,p,ins in rows:
        c=FR if ins else SF
        if e2: ax.plot([e,e2],[y-.13]*2,color=c,lw=3,alpha=.5,zorder=2); [boat(ax,v,y-.2,c,.44,1.25*1.3) for v in (e,(e+e2)/2,e2)]; ax.text(e2+.9,y,'4 to 7',va='center',fontsize=12.5,color=c,**B)
        else: ax.plot([p,e],[y-.13]*2,color=c,lw=3,alpha=.35,zorder=2); boat(ax,e,y-.2,c,.52,1.25*1.3); right=e>=p; ax.text(e+(1.1 if right else -1.1),y,f'{e:.1f}'.replace('-','\u2212'),va='center',ha='left' if right else 'right',fontsize=12.5,color=FR if ins else '#4F7766',**B)
        ax.plot([p,p],[y-.34,y+.34],color=INK,lw=3,zorder=5)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Rectangle((0,0),1,1,fc=FR,label='Loaded inside'),Rectangle((0,0),1,1,fc=SF,label='Loading port unclear'),Line2D([],[],color=INK,lw=3,label='Published rate')],ncol=3,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.12),fontsize=13,handlelength=1,handleheight=1)
    ax.set_yticks([r[0] for r in rows],[r[1] for r in rows],fontsize=12.5); ax.set_xlim(-5,19); ax.set_ylim(-.7,top+.75); ax.set_xlabel('Extra freight, $ a barrel'); ax.set_xticks([0,5,10,15]); clean(ax); ax.set_position([.21,.2,.58,.68]); out(fig,'fig_deals')
def shocks():
    """Share of a year's hire earned so far, after the 2020 and 2026 shocks."""
    S=pd.read_csv(R+'results/shocks.csv'); fig,ax=plt.subplots(figsize=(8.6,4.9)); ax.set_title('Two shocks that looked alike for three months',fontsize=17.5,pad=15,**B)
    ax.axhline(100,color=INK,lw=1.2,ls=(0,(4,3))); ax.text(12,103,"Full year's hire",ha='right',va='bottom',fontsize=13)
    for k,c in (('april_2020',INK),('july_2026',FR)): ax.plot(S.months,S[k],color=c,lw=3.2,marker='o',ms=8)
    ax.text(6.25,S.july_2026[2],'Hormuz, from July 2026',color=FR,va='center',**B); ax.text(12,S.april_2020[4]-22,'Oil storage rush, from April 2020',ha='right',**B)
    ax.set_xlim(0,12.3); ax.set_ylim(0,135); ax.set_xticks([0,3,6,9,12]); ax.set_xlabel('Months since the hire'); ax.set_ylabel("Share of the year's hire earned"); ax.yaxis.set_major_formatter(lambda v,_:f'{v:.0f}%')
    for e in ('top','right'): ax.spines[e].set_visible(False)
    out(fig,'fig_shocks')
if __name__=='__main__':
    for f in (cover,oil_ship,freight_test,strait,months,pairs,bridges,deal_ships,shocks): f()
