"""Three charts drawn from the results: ship deals, what each offer could pay for the crossing, and the price gap against the cost."""
from crossing import *
import glob, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
for f in glob.glob('/usr/share/texmf/fonts/opentype/public/lm/lmroman10-regular.otf')+glob.glob('/usr/share/texmf/fonts/opentype/public/lm/lmromandemi10-regular.otf'): fm.fontManager.addfont(f)
BL,GO,RE,INK,MU,GR='#2F5D4A','#D9C296','#B5474A','#1F1F1F','#6B6B6B','#E6E6E6'
B=dict(fontfamily='LM Roman Demi 10')
plt.rcParams.update({'font.family':'LM Roman 10','font.size':11,'pdf.fonttype':3,'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':MU,'axes.edgecolor':MU,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False})
TITLES={'fig_deals':'Nine ship deals against published rates','fig_ceiling':"What Iraq's discount could pay for the crossing",'fig_gapcost':'Price gap across Hormuz against the cost of crossing'}
def title(fig,n):
    """Bold title, centred over the plot, above the legend if there is one."""
    if n not in TITLES: return
    ax=fig.axes[0]; fig.canvas.draw(); top=ax.get_window_extent().y1; g=ax.get_legend()
    if g is not None: top=max(top,g.get_window_extent().y1)
    y=ax.transAxes.inverted().transform((0,top+fig.dpi*.1))[1]
    ax.text(.5,y,TITLES[n],transform=ax.transAxes,ha='center',va='bottom',fontsize=14,**B)
PLOT_W={'fig_deals':3.5}      # plot width in inches; narrower where row labels are long
def save(fig,n):
    """Crop evenly about the plot area, so centring the file on a page centres the plot and not its left-hand labels."""
    from matplotlib.transforms import Bbox
    ax=fig.axes[0]; W=fig.get_figwidth(); wd=PLOT_W.get(n,5.5)/W; b=ax.get_position(); ax.set_position([.5-wd/2,b.y0,wd,b.height])
    title(fig,n); fig.canvas.draw(); t_=fig.get_tightbbox(); mid=W/2; half=max(mid-t_.x0,t_.x1-mid)+.03
    box=Bbox([[mid-half,t_.y0-.05],[mid+half,t_.y1+.05]])
    fig.savefig(FIGS/f'{n}.pdf',bbox_inches=box,metadata={'CreationDate':None}); plt.close(fig)
def grid(ax,a='y'): getattr(ax,a+'axis').grid(True,color=GR,lw=.8); ax.set_axisbelow(True)
def f_deals():
    """Three June deals are merged into one rounded range, because two of the rates are licensed."""
    fig,ax=plt.subplots(figsize=(7.2,3.7)); t=deals(); d=t[t.date>='2026-07-01']; y=np.arange(len(d))[::-1]; top=len(d); pj=t[t.date<'2026-07-01'].published.mean()
    ax.plot([4,7],[top]*2,color=BL,lw=9,solid_capstyle='round'); ax.plot([pj]*2,[top-.32,top+.32],color=INK,lw=2.2,zorder=5)
    for yy,r in zip(y,d.itertuples()):
        c=BL if r.loaded_inside else '#A9C4B5'; e=(r.extra_low+r.extra_high)/2; ax.plot([r.published,e],[yy,yy],color='#D0D0D0',lw=4,zorder=1); ax.plot(e,yy,'o',ms=10,color=c,mec='white'); ax.plot([r.published]*2,[yy-.32,yy+.32],color=INK,lw=2.2)
    ax.set_yticks([top]+list(y),['June, three deals']+[f"{pd.Timestamp(r.date).strftime('%-d %b')}  {r.ship}" for r in d.itertuples()],fontsize=9.5); ax.axvline(0,color=MU,lw=.8); ax.set_xlabel('Extra freight, $ a barrel'); grid(ax,'x')
    ax.legend(handles=[Line2D([],[],marker='o',ls='',ms=9,color=BL,label='Reported to load inside'),Line2D([],[],marker='o',ls='',ms=9,color='#A9C4B5',label='Loading port unclear'),Line2D([],[],color=INK,lw=2.2,label='Published rate')],frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,1.15),fontsize=9.6); save(fig,'fig_deals')
def could_pay(o):
    """Gap less insurance and delay, under three insurance arrangements, for the offers whose prices were public."""
    o=o[(o.load!='2026-07')|(o.window=='Jul 1-10')]; b=o.gap-o.delay-o.insurance; x=o.assign(one=b,with_cargo=b-o.cargo_cover,two=b-o.insurance).groupby('load')[['one','with_cargo','two']]
    lo,hi=x.min(),x.max(); return pd.DataFrame({c:list(zip(lo[c],hi[c])) for c in lo},index=lo.index)
def f_ceiling():
    """What the offers with public prices could pay for the crossing under three insurance arrangements, beside evidence that doesn't use the published inside rate."""
    K=could_pay(windows()); fig,ax=plt.subplots(figsize=(7.2,4.1)); EV_=[(4,7,None),(9.3,11.1,None),(21,24,'Broker shuttle\nquote'),(12,12,'Kpler')]
    for k,(g_,(a_,b_,l_)) in enumerate(zip(['2026-07','2026-08','2026-10','2026-12'],EV_)):
        for n_,(z,c) in enumerate(((K.loc[g_,'one'],RE),(K.loc[g_,'with_cargo'],GO),(K.loc[g_,'two'],'#E3BDBC'))):
            m=sum(z)/2; h=max(z[1]-z[0],.7); ax.bar(k-.34+.19*n_,h,.18,bottom=m-h/2,color=c)
        c=BL
        if b_>a_: ax.plot([k+.27]*2,[a_,b_],color=c,lw=9 if l_ is None else 5,solid_capstyle='butt')
        else: ax.plot(k+.27,a_,'D',ms=8,color=c,mec='white')
        if l_: ax.text(k+.27+(.1 if k==2 else 0),(a_+b_)/2 if k==2 else a_-1,l_,ha='left' if k==2 else 'center',va='center' if k==2 else 'top',fontsize=9)
    ax.axhline(0,color=MU,lw=.8); ax.set_ylim(0,31); ax.set_xlim(-.6,3.6); ax.set_xticks(range(4),['Early July','August','October','December']); ax.set_xlabel('Offer, by loading month'); ax.set_ylabel('Extra freight, $ a barrel'); grid(ax)
    H=[Patch(fc=RE,label='Could pay, one ship premium'),Patch(fc=GO,label='Could pay, ship and cargo cover'),Patch(fc='#E3BDBC',label='Could pay, two ship premiums'),Patch(fc=BL,label='Reported deals or outside estimate')]
    ax.legend(handles=H,frameon=False,ncol=2,loc='upper center',bbox_to_anchor=(.5,1.2),fontsize=9.6); save(fig,'fig_ceiling')
def f_gapcost(n='fig_gapcost',h=4.1):
    """Quoted gap beside extra freight plus one war premium on the ship at the low, middle, and high quote."""
    C_=gap_against_cost(windows())
    fig,ax=plt.subplots(figsize=(7.2,h)); LS='#EFE4CC'
    for k,r in enumerate(C_.itertuples()):
        lo_,hi_=r.gap_low,r.gap_high
        ax.bar(k-.2,lo_,.34,color='#4A4A4A'); ax.bar(k-.2,hi_-lo_,.34,bottom=lo_,color='#A6A6A6')
        f_=(r.freight_low+r.freight_high)/2; ax.bar(k+.2,f_,.34,color=BL); ax.bar(k+.2,r.cost_low-f_,.34,bottom=f_,color=GO); ax.bar(k+.2,r.cost_high-r.cost_low,.34,bottom=r.cost_low,color=LS); ax.plot([k+.03,k+.37],[r.cost_middle]*2,color=INK,lw=2)
        g_=('at least\n' if k==1 else '')+f'{lo_:.0f} to {hi_:.0f}'; ax.text(k-.2,hi_+.5,g_,ha='center',fontsize=10.5,**B); ax.text(k+.2,r.cost_high+.5,f'{r.cost_low:.0f} to {r.cost_high:.0f}',ha='center',fontsize=10.5,**B)
    ax.set_xticks(range(4),['Qatar,\nlate August','Iraq,\nSeptember','Iraq, December\n(costs to 2 Dec)','Iraq, December\n(costs on 15 Dec)']); ax.set_ylabel('$ a barrel'); ax.set_xlabel('One war premium on the ship, no cover for the cargo',labelpad=8); ax.set_ylim(0,34); grid(ax)
    ax.legend(handles=[Patch(fc='#4A4A4A',label='Quoted price gap'),Patch(fc=BL,label='Extra freight, published'),Patch(fc=GO,label='Insurance, low quote'),Patch(fc=LS,label='Insurance, up to the high quote'),Line2D([],[],color=INK,lw=2,label='Cost at the middle quote')],frameon=False,ncol=2 if h<5 else 3,loc='upper center',bbox_to_anchor=(.5,1.26 if h<5 else 1.14),fontsize=9.6); save(fig,n)
if __name__=='__main__':
    f_deals(); f_ceiling(); f_gapcost()
