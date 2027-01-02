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
    "The main finding: one margin that divides into a wide band for the ship and a thin one for the oil."
    from matplotlib.colors import LinearSegmentedColormap as LC
    fig,ax=plt.subplots(figsize=(9.6,5.9)); ax.axis('off'); ax.set_title('The margin was in the ship, not the oil',fontsize=19,pad=14,**B)
    T,S,O=25.6,22.5,3.2; up,dn=3.2,2.2; w=.13; t=np.linspace(0,1,200); e=t*t*(3-2*t); x0,x1=1+w,5.1
    def band(a0,a1,d,c):
        lo,hi=a0+d*e,a1+d*e; x=x0+(x1-x0)*t
        P=Polygon(np.r_[np.c_[x,hi],np.c_[x,lo][::-1]],fc='none',ec='none'); ax.add_patch(P)
        im=ax.imshow(np.linspace(0,1,400)[None],extent=(x0,x1,lo.min(),hi.max()),aspect='auto',cmap=LC.from_list('b',['#D5D5D2',c]),zorder=1); im.set_clip_path(P)
    band(O,T,up,'#7FA593'); band(0,O,-dn,'#D08A86')
    for x,y,h,c in ((1,0,T,INK),(x1,O+up,S,FR),(x1,-dn,O,LE)): ax.add_patch(Rectangle((x,y),w,h,fc=c,ec='none',zorder=3))
    ax.text(.84,T/2+2.6,'About \\$26',ha='right',va='center',fontsize=19,**B); ax.text(.84,T/2-1.6,'a barrel, for a\ntrader who already\nhad a ship',ha='right',va='center',fontsize=14,linespacing=1.3)
    for n,v,y,c in (('The ship','about \\$23',O+up+S/2,FR),('The oil','about \\$3',-dn+O/2,LE)):
        ax.text(x1+w+.16,y+1.15,n,ha='left',va='center',fontsize=19,color=c,**B); ax.text(x1+w+.16,y-1.35,v,ha='left',va='center',fontsize=15)
    ax.set_xlim(-1.15,7.25); ax.set_ylim(-3.2,T+up+.4); out(fig,'fig_cover')
def oil_ship():
    "Monthly margin of a trader with a ship, split into ship and oil. Labels are whole dollars."
    M=pd.read_csv(R+'results/oil_or_ship.csv',index_col='load'); fig,ax=plt.subplots(figsize=(9,5)); ax.set_title('Ship and oil, month by month',fontsize=17.5,pad=34,**B)
    for i,(k,r) in enumerate(M.iterrows()):
        up=max(r.oil,0); ax.bar(i,r.ship,.64,bottom=up,color=FR); ax.bar(i,r.oil,.64,color=LE)
        ax.text(i,up+r.ship/2,f'{r.ship:.0f}',ha='center',va='center',color='white',fontsize=15,**B)
        big=abs(r.oil)>3; ax.text(i if big else i+.38,r.oil/2,f'{r.oil:.0f}'.replace('-','\u2212'),ha='center' if big else 'left',va='center',color='white' if big else LE,fontsize=15,**B)
    ax.axhline(0,color=INK,lw=1); ax.set_xticks(range(7),['July','August','September','October','November','December','January'],fontsize=13); ax.tick_params(length=0); ax.set_ylabel('$ a barrel'); ax.set_ylim(-11,53); ax.set_xlim(-.55,6.55)
    for x,t,c in ((.27,'The ship',FR),(.57,'The oil',LE)): ax.add_patch(Rectangle((x,1.035),.025,.04,fc=c,transform=ax.transAxes,clip_on=False)); ax.text(x+.035,1.055,t,transform=ax.transAxes,va='center',fontsize=14)
    ax.spines[['top','right','left','bottom']].set_visible(False); ax.grid(axis='y',color='#E9E9E9'); ax.set_axisbelow(True); ax.tick_params(axis='x',pad=8); out(fig,'fig_oilship')
def freight_test():
    "The July to January average if ships earned only part of the published rate."
    F=pd.read_csv(R+'results/freight_test.csv',index_col=0); fig,ax=plt.subplots(figsize=(9,4.8)); ax.set_title('If ships earned less than the published rate',fontsize=17.5,pad=34,**B)
    for i,(k,r) in enumerate(F.iterrows()):
        ax.bar(i,r.oil,.58,color=LE); ax.bar(i,r.ship,.58,bottom=r.oil,color=FR)
        for y,v in ((r.oil/2,r.oil),(r.oil+r.ship/2,r.ship)): ax.text(i,y,f'{v:.1f}',ha='center',va='center',color='white',fontsize=15,**B)
    ax.set_xticks(range(4),['Published\nrate','Three-quarters','Half','A third'],fontsize=13.5); ax.tick_params(length=0); ax.set_ylabel('$ a barrel, July to January average'); ax.set_ylim(0,28); ax.set_xlim(-.55,3.55)
    for x,t,c in ((.27,'The ship',FR),(.57,'The oil',LE)): ax.add_patch(Rectangle((x,1.035),.025,.04,fc=c,transform=ax.transAxes,clip_on=False)); ax.text(x+.035,1.055,t,transform=ax.transAxes,va='center',fontsize=14)
    ax.spines[['top','right','left']].set_visible(False); ax.grid(axis='y',color='#E9E9E9'); ax.set_axisbelow(True); out(fig,'fig_freighttest')
if __name__=='__main__':
    for f in (cover,oil_ship,freight_test,strait,months,pairs): f()
