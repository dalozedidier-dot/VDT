"""Graphique descriptif des moyennes des groupes réservés."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
root=Path(__file__).parent
fig,axes=plt.subplots(1,2,figsize=(11.6,4.7))
fig.subplots_adjust(left=.23,right=.94,top=.72,bottom=.18,wspace=.31)
fig.text(.032,.90,'Prévoir la prochaine variation',fontsize=20,color='#143651',weight='bold')
fig.text(.032,.817,'Erreur absolue moyenne sur les groupes réservés. Une barre courte indique une prévision plus précise.',fontsize=11,color='#344c5c')
labels=['État et temps','Variation récente','Trois variations','Trajet enrichi','Arbres']
cols=['present','recent','history','enriched','trees']
for i,(ax,k,heading,unit) in enumerate(zip(axes,['kit','erk'],['Batteries  ·  67 programmes','ERK  ·  81 fichiers'],['Capacité estimée (Ah)','Rapport de fluorescence (sans unité)'])):
    a=pd.read_csv(root/'results'/f'{k}_scores.csv').iloc[-1]
    y=np.arange(5)
    v=a[cols].to_numpy(dtype=float)
    ax.barh(y,v,height=.48,color=['#a6bbc5','#a6bbc5','#4a7289','#007a70','#99451b'])
    for j,w in enumerate(v):ax.text(w+max(v)*.025,j,f'{w:.4f}'.replace('.',','),va='center',fontsize=10,color='#143651')
    ax.set_yticks(y,labels if i==0 else ['']*5)
    ax.set_xlim(0,max(v)*1.3)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(length=0,pad=10,labelsize=11,colors='#29485d')
    for s in ax.spines.values():s.set_visible(False)
    ax.set_title(heading,loc='left',fontsize=12,color='#143651',weight='bold')
    ax.set_xlabel(unit,labelpad=9,color='#29485d')
fig.text(.032,.035,'Mêmes poids par groupe dans chaque étude. Les deux unités et les échelles sont différentes.',fontsize=10,color='#435f71')
fig.savefig(root/'comparaison.png',dpi=180)
