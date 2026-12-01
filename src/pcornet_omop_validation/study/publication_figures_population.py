"""Publication figures for the clarified population terminology.

Read the canonical publication aggregate JSON and the versioned 48-row S4 CSV.
No patient-level data, estimated values, or image transformations are used.
"""
from __future__ import annotations
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BLUE='#0072B2'; ORANGE='#D55E00'; GREEN='#009E73'; GRAY='#666666'; LIGHT='#D5D5D5'; DARK='#242424'

def panel(ax,letter,title):
    ax.set_title(title,loc='left',fontsize=11,weight='bold',pad=10)
    ax.text(-.055,1.045,letter,transform=ax.transAxes,fontsize=12,weight='bold',va='bottom')

def clean(ax):
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=9)

def box(ax,x,y,w,h,head,body,face='#EAF4FA',edge='#B7B7B7',fontsize=9.5):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.008,rounding_size=.015',facecolor=face,edgecolor=edge,lw=.8,transform=ax.transAxes))
    ax.text(x+w/2,y+h*.70,head,ha='center',va='center',weight='bold',fontsize=fontsize,transform=ax.transAxes)
    ax.text(x+w/2,y+h*.29,body,ha='center',va='center',fontsize=fontsize-.5,linespacing=1.25,transform=ax.transAxes)

def arrow(ax,x1,y1,x2,y2):
    ax.annotate('',xy=(x2,y2),xytext=(x1,y1),xycoords='axes fraction',arrowprops={'arrowstyle':'->','color':GRAY,'lw':1.15,'shrinkA':2,'shrinkB':2})

def figure1(data):
    c=data['stage_c']['primary']['D0']; d=data['stage_d']; f=d['fixed']['90_day']; e=d['end_to_end']['90_day']; q=d['source_only_complement']['90_day']
    assert c['pcornet']==c['omop']+c['source_only'] and c['omop']==c['shared']
    assert e['pcornet_eligible']==f['eligible']+q['source_only_eligible'] and e['omop_eligible']==f['eligible']
    assert e['pcornet_events']==f['pcornet_events']+q['source_only_events'] and f['pcornet_events']==f['omop_events']==e['omop_events']
    fig=plt.figure(figsize=(11.5,6.2)); gs=fig.add_gridspec(2,1,height_ratios=[.90,1.10],left=.055,right=.965,top=.91,bottom=.08,hspace=.44)
    a=fig.add_subplot(gs[0]);a.axis('off');panel(a,'a','Stroke cohort membership: technical agreement does not prevent exclusion')
    box(a,.02,.31,.26,.46,'PCORnet base stroke cohort',f"{c['pcornet']:,} patients",fontsize=10)
    box(a,.375,.54,.275,.28,'Retained in OMOP',f"{c['omop']:,} patients ({100*c['omop']/c['pcornet']:.1f}%)",'#EAF4FA')
    box(a,.375,.13,.275,.28,'Excluded from OMOP',f"{c['source_only']:,} patients ({100*c['source_only']/c['pcornet']:.1f}%)",'#FBEDE6')
    arrow(a,.285,.54,.37,.68);arrow(a,.285,.54,.37,.27)
    a.text(.69,.68,'Mapped destinations and\nretained values agreed',va='center',fontsize=9.7,color=BLUE,transform=a.transAxes)
    a.text(.69,.27,'Selected stroke diagnosis\nlacked a recorded date',va='center',fontsize=9.7,color=ORANGE,transform=a.transAxes)
    b=fig.add_subplot(gs[1]);b.axis('off');panel(b,'b','90-day follow-up eligibility: the fixed cohort is the eligible OMOP population')
    box(b,.02,.32,.255,.50,'Eligible PCORnet population',f"{e['pcornet_eligible']:,} patients\nRisk {e['pcornet_risk_percent']:.1f}%",fontsize=9.8)
    box(b,.36,.58,.29,.33,'90-day fixed cohort',f"{f['eligible']:,} patients\nRisk {f['pcornet_risk_percent']:.1f}% in both CDMs",'#EAF4FA')
    box(b,.36,.10,.29,.33,'Eligible excluded patients',f"{q['source_only_eligible']:,} patients\nRisk {q['source_only_risk_percent']:.1f}% in PCORnet",'#FBEDE6')
    arrow(b,.28,.57,.355,.745);arrow(b,.28,.57,.355,.265)
    box(b,.72,.58,.26,.33,'Eligible OMOP population',f"Same {e['omop_eligible']:,} patients\nRisk {e['omop_risk_percent']:.1f}%",'#EAF6F2')
    arrow(b,.655,.745,.715,.745)
    b.text(.85,.32,f"End-to-end difference\n+{e['risk_difference_pp']:.2f} percentage points",ha='center',va='center',weight='bold',fontsize=10,color=ORANGE,transform=b.transAxes)
    return fig

def figure3(data):
    d=data['stage_d'];fig=plt.figure(figsize=(11.0,5.9));gs=fig.add_gridspec(2,2,height_ratios=[1.0,1.0],left=.10,right=.97,top=.91,bottom=.13,wspace=.38,hspace=.60)
    a=fig.add_subplot(gs[0,0]);panel(a,'a','Fixed-cohort outcomes agree')
    for y,key in [(1,'30_day'),(0,'90_day')]:
        v=d['fixed'][key];p=v['pcornet_risk_percent'];a.scatter(p,y,s=87,facecolor='white',edgecolor=BLUE,lw=1.7,zorder=3);a.scatter(v['omop_risk_percent'],y,s=40,color=ORANGE,zorder=4)
        a.text(p+.45,y,f"{p:.1f}% = {v['omop_risk_percent']:.1f}%",va='center',fontsize=10,weight='bold')
    a.set(yticks=[1,0],yticklabels=['30 days','90 days'],xlabel='Acute-care risk (%)',xlim=(15,36),ylim=(-.35,1.35));clean(a)
    b=fig.add_subplot(gs[0,1]);panel(b,'b','Unadjusted risk differs by population');q=d['source_only_complement']['90_day'];vals=[q['shared_risk_percent'],q['source_only_risk_percent']];bars=b.bar([0,1],vals,width=.53,color=[BLUE,GRAY]);b.set(ylim=(0,35),ylabel='90-day acute-care risk (%)',xticks=[0,1],xticklabels=[f"90-day fixed cohort\nn={q['shared_eligible']:,}",f"90-day-eligible excluded\nn={q['source_only_eligible']:,}"]);clean(b)
    for bar,v in zip(bars,vals):b.text(bar.get_x()+bar.get_width()/2,v+.75,f'{v:.1f}%',ha='center',fontsize=10,weight='bold')
    c=fig.add_subplot(gs[1,:]);panel(c,'c','Encounter-date fallback restores outcome agreement');margin=d['reproducibility_tolerances']['risk_difference_pp'];c.axvspan(-margin,margin,color='#E5F4ED');c.axvline(0,color=GRAY,lw=.9)
    for y,key in [(1,'30_day'),(0,'90_day')]:
        a0=d['end_to_end'][key]['risk_difference_pp'];b0=d['fallback_end_to_end'][key]['risk_difference_pp'];c.plot([b0,a0],[y,y],color=LIGHT,lw=2);c.scatter(a0,y+.05,s=70,color=ORANGE,zorder=3);c.scatter(b0,y-.05,s=75,marker='^',color=GREEN,zorder=3);c.text(a0+.035,y+.05,f'{a0:+.2f}',va='center',weight='bold',fontsize=10);c.text(b0-.045,y-.18,f'{b0:+.2f}',ha='right',va='center',color=GREEN,weight='bold',fontsize=10)
    c.set(yticks=[1,0],yticklabels=['30 days','90 days'],xlabel='OMOP − PCORnet risk difference (percentage points)',xlim=(-.65,2.25),ylim=(-.42,1.45));clean(c)
    c.legend(handles=[plt.Line2D([],[],marker='o',color=ORANGE,ls='None',label='Original end-to-end'),plt.Line2D([],[],marker='^',color=GREEN,ls='None',label='Encounter-date fallback')],loc='upper right',frameon=False,ncol=2,fontsize=9)
    fig.text(.5,.037,f'Shaded band: prespecified empirical reproducibility tolerance of ±{margin:.1f} percentage points.',ha='center',fontsize=9,color=GRAY)
    return fig

def figure4(data):
    e=data['stage_e'];feat=['Age','Female','Index length of stay','Prior acute-care encounters','Prior all encounters','Prior ischemic stroke'];models=list(e['models']);mlab=['Logistic','Ridge logistic','Gradient boosting']
    fig=plt.figure(figsize=(11.2,6.35));gs=fig.add_gridspec(2,2,width_ratios=[1.04,1],height_ratios=[1.02,.98],left=.20,right=.975,top=.91,bottom=.10,wspace=.40,hspace=.57)
    a=fig.add_subplot(gs[:,0]);y=np.arange(6)[::-1];v=[abs(e['end_to_end_feature_smd'][x]) for x in feat];f=[abs(e['fixed_feature_smd'][x]) for x in feat]
    for yy,x,z in zip(y,f,v):a.plot([x,z],[yy,yy],lw=2,color=LIGHT);a.scatter(x,yy,s=64,facecolors='white',edgecolors=BLUE,lw=1.5,zorder=3);a.scatter(z,yy,s=66,color=ORANGE,zorder=3)
    a.axvline(.10,ymax=.88,color=GRAY,lw=1,ls='--');a.set(yticks=y,yticklabels=feat,ylim=(-.4,5.75),xlim=(-.008,.183),xlabel='Absolute standardized mean difference');clean(a);panel(a,'a','Predictor distributions')
    a.legend(handles=[plt.Line2D([],[],color=BLUE,marker='o',mfc='white',ls='None',label='Fixed cohort'),plt.Line2D([],[],color=ORANGE,marker='o',ls='None',label='End-to-end')],frameon=False,ncol=2,loc='upper right',fontsize=8.6)
    b=fig.add_subplot(gs[0,1]);panel(b,'b','PCORnet AUROC by population');yy=np.arange(3)[::-1]
    for y,k in zip(yy,models):
        v=e['models'][k];f=v['fixed_pcornet_auroc'];g=v['end_pcornet_auroc'];b.plot([f,g],[y,y],lw=2,color=LIGHT);b.scatter(f,y,s=68,facecolors='white',edgecolors=BLUE,lw=1.5,zorder=3);b.scatter(g,y,s=70,color=BLUE,zorder=3);b.annotate(f'{f:.3f}',(f,y),xytext=(0,-17),textcoords='offset points',ha='center',fontsize=8.5);b.annotate(f'{g:.3f}',(g,y),xytext=(0,10),textcoords='offset points',ha='center',fontsize=8.5,weight='bold')
    b.set(yticks=yy,yticklabels=mlab,ylim=(-1.20,2.55),xlim=(.575,.651),xlabel='AUROC');clean(b)
    b.legend(handles=[plt.Line2D([],[],color=BLUE,marker='o',ls='None',label='Eligible (n=6,508)'),plt.Line2D([],[],color=BLUE,marker='o',mfc='white',ls='None',label='Fixed (n=3,822)')],frameon=False,loc='lower center',bbox_to_anchor=(.5,.008),fontsize=8.1,ncol=2,handletextpad=.25,columnspacing=.8)
    c=fig.add_subplot(gs[1,1]);c.axis('off');panel(c,'c','Prediction agreement and error')
    c.text(.025,.84,'Model',weight='bold',fontsize=8.7,transform=c.transAxes);c.text(.49,.84,'Fixed-cohort test\nprediction MAD',color=BLUE,weight='bold',fontsize=8.5,ha='center',transform=c.transAxes);c.text(.89,.84,'End-to-end\nBrier difference',color=ORANGE,weight='bold',fontsize=8.5,ha='center',transform=c.transAxes)
    for y,k,l in zip((.63,.43,.23),models,mlab):
        v=e['models'][k];mad=v['fixed_probability_mad'];bd=v['end_omop_brier']-v['end_pcornet_brier'];c.text(.025,y,l,transform=c.transAxes,fontsize=8.6,va='center');c.text(.49,y,'<0.001' if mad<.001 else f'{mad:.3f}',transform=c.transAxes,fontsize=9,color=BLUE,ha='center',va='center');c.text(.89,y,f'{bd:+.3f}',transform=c.transAxes,fontsize=9,color=ORANGE,ha='center',va='center');c.plot([.025,.985],[y-.10,y-.10],transform=c.transAxes,lw=.6,color='#E4E4E4')
    c.text(.025,.075,'Brier difference = OMOP minus PCORnet.\nEnd-to-end comparison uses different test sets.',transform=c.transAxes,fontsize=8.3,color=GRAY,va='top')
    return fig

FEATURES=[('index_length_of_stay_days','Index length of stay'),('prior_365d_acute_care_encounter_count','Prior acute-care encounters'),('prior_365d_all_encounter_count','Prior all encounters'),('age_at_index_years','Age'),('female_indicator','Female'),('prior_365d_ischemic_stroke_indicator','Prior ischemic stroke')]
CONTRASTS=[('end_to_end','Eligible PCORnet vs OMOP','Different test sets: 1,939 vs 1,140'),('selection_within_pcornet','Eligible vs fixed-cohort PCORnet','Common test set: 1,140'),('representation_fixed','Fixed cohort: PCORnet vs OMOP','Common test set: 1,140'),('representation_fallback','Eligible PCORnet vs fallback OMOP','Common test set: 1,939')]

def read_s4(path):
    rows={}
    with open(path,newline='',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            a=float(r['left_permutation_auroc']);b=float(r['right_permutation_auroc']);d=float(r['delta_permutation_auroc']);assert abs((b-a)-d)<1e-12;rows[(r['contrast'],r['model'],r['feature'])]=d
    assert len(rows)==48
    return rows

def figure_s4(rows):
    fig,axes=plt.subplots(2,2,figsize=(11.5,7.2),sharex=True);fig.subplots_adjust(top=.88,bottom=.13,left=.22,right=.97,hspace=.38,wspace=.20)
    for i,(contrast,head,sub) in enumerate(CONTRASTS):
        ax=axes.flat[i];y=np.arange(6)[::-1];ax.axvline(0,color=GRAY,lw=.95)
        for k,(feature,label) in enumerate(FEATURES):
            ax.scatter(rows[(contrast,'random_forest',feature)],y[k]+.11,s=48,color=BLUE,marker='o',zorder=4);ax.scatter(rows[(contrast,'xgboost',feature)],y[k]-.11,s=48,color=ORANGE,marker='D',zorder=4)
        ax.set(xlim=(-.011,.0072),ylim=(-.6,5.6),xticks=[-.010,-.005,0,.005],yticks=y,yticklabels=[f[1] for f in FEATURES] if i%2==0 else ['']*6);ax.grid(axis='x',alpha=.15);ax.set_title(f'{chr(97+i)}  {head}\n{sub}',fontsize=10,weight='bold',loc='left',pad=9);clean(ax);ax.tick_params(axis='y',length=0)
    fig.supxlabel('Change in permutation importance (right minus left, AUROC units)',y=.075,fontsize=9.8)
    fig.legend(handles=[plt.Line2D([],[],color=BLUE,marker='o',ls='None',label='Random forest'),plt.Line2D([],[],color=ORANGE,marker='D',ls='None',label='XGBoost')],loc='upper center',bbox_to_anchor=(.60,.987),frameon=False,ncol=2)
    fig.text(.52,.032,'Exploratory model attribution. Differences are descriptive, not causal effects or statistical tests.',ha='center',fontsize=9,color=GRAY)
    return fig

if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    ap=argparse.ArgumentParser();ap.add_argument('--data',required=True);ap.add_argument('--s4',required=True);ap.add_argument('--output',required=True);args=ap.parse_args();data=json.loads(Path(args.data).read_text());out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    for name,fig in [('Figure1',figure1(data)),('Figure3',figure3(data)),('Figure4',figure4(data)),('SupplementaryFigureS4',figure_s4(read_s4(args.s4)))]:
        for ext in ['png','pdf','svg']:fig.savefig(out/f'{name}.{ext}',dpi=300,facecolor='white',bbox_inches=None)
        plt.close(fig)
