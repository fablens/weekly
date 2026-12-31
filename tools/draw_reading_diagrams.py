"""Render bilingual Fab Note concept SVGs with Matplotlib.

Usage: python3 tools/draw_reading_diagrams.py /path/to/IBMPlexSansKR
Regular.ttf and SemiBold.ttf are required. The normal site build reuses the
committed SVGs, so it does not require the plotting environment or font files.
"""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
from reading_diagrams import SPECS

ROOT=Path(__file__).resolve().parent.parent
FONT=Path(sys.argv[1])
REG=FontProperties(fname=FONT/'Regular.ttf')
BOLD=FontProperties(fname=FONT/'SemiBold.ttf')
BG,Y,FG,MUT,LINE='#191919','#ffc400','#f5f1e7','#c8c1b0','#504a3a'
plt.rcParams.update({'svg.fonttype':'path','svg.hashsalt':'weekly-concepts-v1'})

def label(ax,x,y,s,size=24,color=FG,bold=False,ha='left'):
    ax.text(x,y,s,fontsize=size,color=color,fontproperties=BOLD if bold else REG,
            va='center',ha=ha)

def box(ax,x,y,w,h,fill='#25241f',edge=LINE):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fill,edgecolor=edge,linewidth=1.2))

def arrow(ax,a,b):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='->',mutation_scale=18,
                                linewidth=1.5,color=Y))

def draw(n,lang,spec):
    kind,ko,en,rows=spec; j=0 if lang=='ko' else 1
    fig=plt.figure(figsize=(7.2,4.7),facecolor=BG)
    ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    size=24 if lang=='ko' else 20
    if kind in ('flow','factors','levels','formula'):
        count=len(rows)
        for i,row in enumerate(rows):
            y=.79-i*(.66/max(1,count-1));h=.15 if count==4 else .18
            x=.07;w=.86
            if kind=='levels':
                w=[.52,.69,.86][i];x=(1-w)/2
            box(ax,x,y-h/2,w,h,fill='#28261d' if i==count-1 else '#202020',edge=Y if i==count-1 else LINE)
            if kind!='levels':label(ax,x+.035,y,f'{i+1:02d}',14,Y,True)
            if kind=='levels':
                title,description=row[j].split('·',1)
                label(ax,.5,y+.035,title.strip(),28,Y,True,ha='center')
                label(ax,.5,y-.035,description.strip(),22,FG,ha='center')
            else:
                label(ax,x+.115,y,row[j],size,Y if i==count-1 else FG,True)
            if i<count-1 and kind in ('flow','formula'):
                if kind=='formula':label(ax,.5,y-h/2-.075,'×' if i==0 else '=',23,Y,ha='center')
                else:arrow(ax,(.5,y-h/2-.012),(.5,y-h/2-.11))
            if kind=='factors':
                ax.add_patch(Circle((.035,y),.007,facecolor=Y))
    elif kind=='compare':
        for i,(title,body) in enumerate([(rows[0],rows[1]),(rows[2],rows[3])]):
            y=.55 if i==0 else .12
            box(ax,.065,y,.87,.32,edge=Y if i==0 else LINE)
            for k in range(4):
                box(ax,.1+k*.008,y+.12+k*.035,.10,.033,fill=Y if i==0 else '#8e866e',edge=BG)
            label(ax,.26,y+.215,title[j],size,Y,True)
            label(ax,.10,y+.075,body[j],24 if lang=='ko' else 21,FG)
    elif kind=='package':
        box(ax,.10,.15,.80,.13,fill='#83713e',edge=Y)
        label(ax,.50,.215,rows[3][j],24,BG,True,ha='center')
        box(ax,.10,.30,.80,.12,fill=Y,edge=Y)
        label(ax,.50,.36,rows[2][j],24,BG,True,ha='center')
        box(ax,.35,.45,.30,.27,fill='#444138',edge=Y)
        label(ax,.50,.585,rows[1][j],26,Y,True,ha='center')
        for x in [.14,.71]:
            for layer in range(5):box(ax,x,.45+layer*.045,.15,.038,fill=Y,edge=BG)
            label(ax,x+.075,.79,rows[0][j],24,Y,True,ha='center')
    elif kind=='cycle':
        centers=[(.28,.77),(.72,.77),(.72,.27),(.28,.27)]
        for i,((x,y),row) in enumerate(zip(centers,rows)):
            box(ax,x-.2,y-.13,.4,.26,edge=Y)
            label(ax,x,y+.04,f'{i+1:02d}',14,Y,True,ha='center')
            # Two short lines keep the loop legible on a phone.
            value=row[j]
            if lang=='en' and len(value)>18:value=value.replace(' and ','\nand ').replace('Delayed ','Delayed\n')
            label(ax,x,y-.035,value,22 if lang=='ko' else 19,FG,True,ha='center')
        arrow(ax,(.49,.77),(.51,.77));arrow(ax,(.72,.60),(.72,.44))
        arrow(ax,(.51,.27),(.49,.27));arrow(ax,(.28,.44),(.28,.60))
    elif kind=='pitch':
        for index,y in enumerate([.66,.27]):
            label(ax,.08,y+.18,rows[index][j],24,Y,True)
            for i in range(10):
                x=.09+i*.083+(0.024 if index and i%2 else 0)
                box(ax,x,y-.08,.025,.16,fill=Y if i%2 else FG,edge='none')
        label(ax,.50,.055,rows[2][j],22,MUT,ha='center')
    out=ROOT/'img/reading'/f'concept-{n:02d}-{lang}.svg'
    fig.savefig(out,format='svg',metadata={'Date':None,'Title':ko if lang=='ko' else en,
                'Description':'Qualitative concept diagram derived from the original Fab Note; not to scale.'})
    plt.close(fig)

if __name__=='__main__':
    (ROOT/'img/reading').mkdir(parents=True,exist_ok=True)
    for n,spec in SPECS.items():
        for lang in ('ko','en'):draw(n,lang,spec)
    print(f'{len(SPECS)*2} concept SVGs rendered')
