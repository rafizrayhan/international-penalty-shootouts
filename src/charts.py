"""The three charts in the README and article."""
from pathlib import Path
import pandas as pd, numpy as np, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from statsmodels.stats.proportion import proportion_confint
import statsmodels.formula.api as smf
import glob
for f in glob.glob(str(Path(__file__).resolve().parents[1]/'fonts'/'*.ttf')): fm.fontManager.addfont(f)
# Uses Figtree if a fonts/ folder with its .ttf files is present, otherwise the default font
mpl.rcParams.update({'font.family':['Figtree','DejaVu Sans'],'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9AA6A1','axes.labelcolor':'#14231C','xtick.color':'#3D4A43','ytick.color':'#3D4A43','figure.dpi':100})
INK='#14231C'; GREEN='#0A6B3B'; RED='#D63A47'; GREY='#8DA199'
ROOT=Path(__file__).resolve().parents[1]; m=pd.read_csv(ROOT/'data/model_table.csv',parse_dates=['date'])
# 1 dot and range
nn=m[m.venue!=0]; hw=np.where(nn.venue==1,nn.won,1-nn.won)
rows=[('Team shooting first',m.won.sum(),len(m)),('Higher-rated team (Elo)',int(np.where(m.ediff>0,m.won,1-m.won).sum()),len(m)),('Home team\n(non-neutral venues only)',int(hw.sum()),len(nn))]
fig,ax=plt.subplots(figsize=(10,5))
for i,(lab,k,n) in enumerate(rows[::-1]):
    lo,hi=proportion_confint(k,n,method='wilson'); p=k/n
    ax.plot([lo*100,hi*100],[i,i],color=GREEN,lw=6,alpha=.25,solid_capstyle='round'); ax.plot(p*100,i,'o',color=GREEN,ms=13)
    ax.text(p*100,i+.28,f'{p*100:.0f}%',ha='center',fontweight=700,color=INK,fontsize=14)
    ax.text(p*100,i-.3,f'{k} of {n} shootouts',ha='center',va='center',color='#3D4A43',fontsize=11,bbox=dict(fc='white',ec='none',pad=1.5))
ax.axvline(50,color=GREY,ls='--',lw=1.5); ax.text(50,2.62,'Coin flip',ha='center',color=GREY,fontsize=11,bbox=dict(fc='white',ec='none',pad=1.5))
ax.plot([60,60],[1.6,2.45],color=RED,lw=2); ax.text(60.6,2.42,'Famous study:\nfirst shooter wins 60%',color=RED,fontsize=11,va='top')
ax.set_yticks(range(3)); ax.set_yticklabels([r[0] for r in rows[::-1]],fontsize=12.5,color=INK); ax.set_xlim(35,80); ax.set_ylim(-.5,2.8)
ax.set_xlabel('Share of shootouts won (dot), with 95% range (bar)'); ax.spines['left'].set_visible(False); ax.tick_params(axis='y',length=0)
ax.set_title('Who wins international penalty shootouts?',loc='left',fontsize=18,fontweight=700,color=INK,pad=14)
fig.text(.01,.01,'268 international shootouts where the first shooter is recorded, 1976 to 2026. Data: martj42 international results.',fontsize=9.5,color='#5B6B63')
fig.tight_layout(rect=(0,.03,1,1)); fig.savefig(str(ROOT)+'/charts/who_wins.png',dpi=150,facecolor='white'); plt.close()
# 2 elo gap vs win prob
d=m.copy(); d['gap']=d.ediff*100
fit=smf.logit('won ~ ediff',d).fit(disp=0)
fig,ax=plt.subplots(figsize=(10,5.5)); lo_,hi_=(d.gap.quantile(.05),d.gap.quantile(.95)); xs=np.linspace(lo_,hi_,200); xs_all=np.linspace(-300,300,200)
ax.plot(xs_all,100/(1+10**(-xs_all/400)),color=GREY,lw=2.5,ls='--',label='Expected result in a normal match (Elo expected score)')
ax.plot(xs,100*fit.predict(pd.DataFrame({'ediff':xs/100})),color=GREEN,lw=3,label='Shootouts (fitted, over the range of the data)')
bins=[-1000,-150,-50,50,150,1000]; d['b']=pd.cut(d.gap,bins)
g=d.groupby('b',observed=True).agg(x=('gap','median'),p=('won','mean'),n=('won','size'))
ax.scatter(g.x.clip(-290,290),g.p*100,s=g.n*4,color=GREEN,alpha=.35,edgecolor=GREEN,label='Actual shootouts, grouped (size = number)')
ax.axhline(50,color='#C9D3CE',lw=1); ax.set_xlim(-300,300); ax.set_ylim(0,100)
ax.set_xlabel('Elo rating gap: first shooter minus second shooter'); ax.set_ylabel('Chance of winning (%)')
ax.legend(frameon=False,loc='upper left',fontsize=11)
ax.set_title('Once it goes to penalties, the better team barely has an edge',loc='left',fontsize=17,fontweight=700,color=INK,pad=14)
fig.text(.01,.01,'Elo ratings calculated from 50,000 international matches with a method based on World Football Elo. Shootouts fitted by logistic regression.',fontsize=9.5,color='#5B6B63')
fig.tight_layout(rect=(0,.03,1,1)); fig.savefig(str(ROOT)+'/charts/strength.png',dpi=150,facecolor='white'); plt.close()
# 3 by decade
d['dec']=(d.date.dt.year//10*10).clip(lower=1990); g=d.groupby('dec').won.agg(['sum','size'])
fig,ax=plt.subplots(figsize=(10,5))
for i,(dec,(k,n)) in enumerate(g.iterrows()):
    lo,hi=proportion_confint(k,n,method='wilson'); ax.bar(i,k/n*100,color=GREEN,width=.6); ax.plot([i,i],[lo*100,hi*100],color=INK,lw=1.5)
    ax.text(i,4,f'{n}\nshootouts',ha='center',color='white',fontsize=10.5,fontweight=600); ax.text(i+.06,k/n*100+2,f'{k/n*100:.0f}%',ha='left',fontweight=700,color=INK)
ax.axhline(50,color=GREY,ls='--',lw=1.5); ax.set_xticks(range(len(g))); ax.set_xticklabels(['Up to 1990s' if x==1990 else f'{x}s' for x in g.index])
ax.set_ylim(0,100); ax.set_ylabel('First shooter won (%)')
ax.set_title('No lasting first-shooter edge across the decades',loc='left',fontsize=17,fontweight=700,color=INK,pad=14)
fig.text(.01,.01,'Black lines show the 95% range. The trend over time is not statistically significant (p = 0.24).',fontsize=9.5,color='#5B6B63')
fig.tight_layout(rect=(0,.03,1,1)); fig.savefig(str(ROOT)+'/charts/by_decade.png',dpi=150,facecolor='white'); plt.close()
print('charts saved')
