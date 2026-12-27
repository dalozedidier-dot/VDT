"""Konza. Comparaisons descriptives intra-bloc entre demi-blocs, sans pseudo-réplication."""
from validation import *

def konza(root,out):
    inputs=[]
    for i,md in enumerate(['9e0d1722c1a6c59e416a159ebe421f2e','b2efe0a7674b460115eb306c72cf1379']):
        path=root/f'cee{i}.csv'
        if digest(path,'md5')!=md:raise ValueError(path)
        inputs.append(pd.read_csv(path))
    a,b=inputs
    keys=['block','halfblock','Plot','no_drt_legacy','Treatment']
    schema=a[keys].drop_duplicates()
    if len(schema)!=24 or len(schema.merge(b[keys].drop_duplicates()))!=24:raise ValueError('plots')
    if a.duplicated(['Plot','Year']).any():raise ValueError('duplicates')
    schema.groupby(['block','halfblock','Treatment','no_drt_legacy']).size().rename('plots').to_csv(out/'konza_design.csv')
    frames=[]
    for species,tab,cols in [('AM',a,[a.columns[3]])]+[(n,t,['Height','leaves','SLA','damage']) for n,t in b.groupby('Species')]:
        for col in cols:
            agg=tab.groupby(keys+['Year'])[col].agg(['mean','count','size']).reset_index()
            half=agg.groupby(['block','halfblock','no_drt_legacy','Year']).agg(value=('mean','mean'),plots=('mean','count'),measured=('count','sum'),total=('size','sum')).reset_index()
            frames.append(half.assign(trait=col,species=species))
    h=pd.concat(frames)
    h.to_csv(out/'konza_halfblocks.csv',index=False)
    pairs=h.pivot(index=['trait','species','Year','block'],columns='no_drt_legacy',values='value')
    pairs=pairs.dropna(subset=[0,1])[[0,1]]
    pairs['difference']=pairs[1]-pairs[0]
    pairs.to_csv(out/'konza_pairs.csv')
    print(pairs.head(8))
if __name__=='__main__':konza(Path(sys.argv[1]),Path(sys.argv[2]))
