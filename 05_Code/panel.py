import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline


def compare(err, delta, seed):
    if delta <= 0 or len(err) < 2 or not np.isfinite(err).all():
        raise ValueError("Contraste invalide")
    rng = np.random.default_rng(seed)
    lo, hi = np.quantile(rng.choice(err, (2000,len(err))).mean(1), [.025,.975])
    return dict(gain=err.mean(), IC95=[lo,hi], delta=delta,
                position="au-dessus" if lo > delta else "en dessous" if hi < delta else "incertain")


def simulate(seed=804):
    rng = np.random.default_rng(seed)
    n = 900
    state, env, resources, trace, latent = rng.normal(size=(5,n))
    sigmoid = lambda x: 1 / (1 + np.exp(-x))
    panel = rng.binomial(12, sigmoid(latent[:,None] + np.linspace(-1,1,8))) / 12
    cp = (panel >= .75).mean(1)
    # Deuxième mesure avant les défis futurs, suivi complet par construction.
    updated = state + rng.normal(size=n)
    lost = rng.binomial(1,.4,n)
    renewal = lost * rng.binomial(1,.5,n)
    score = .4*state + .3*env + .2*resources + .5*trace + latent + .4*updated - lost + 2*renewal
    X = np.column_stack([state,env,resources,trace,cp,updated,lost,renewal])
    result = {"seed":seed, "n_dev":600, "n_test":300, "exclusions":0}
    for case, signal in [('signal',score), ('null',state*.4)]:
        # Deux panels de défis distincts et deux ensembles disjoints de lignées.
        y = rng.binomial(1, sigmoid(signal[:,None] + np.array([-.6,.6,-.4,.4])))
        errors, metrics = {}, {}
        models = {'M'+str(i):X[:,:i+1] for i in range(5)}
        models.update(mean=np.column_stack([X[:,:4],panel.mean(1)]),
                      placebo=np.column_stack([X[:,:4],rng.normal(size=n)]),
                      M4_late=X[:,:7], M5=X)
        for key, features in models.items():
            train = np.repeat(features[:600],2,axis=0)
            model = make_pipeline(StandardScaler(), LogisticRegression())
            model.fit(train,y[:600,:2].ravel())
            p = model.predict_proba(features[600:])[:,1].repeat(2).reshape(-1,2)
            obs = y[600:,2:]
            errors[key] = ((obs-p)**2).mean(1)
            metrics[key] = dict(Brier=errors[key].mean(), bias=(p-obs).mean(),
                                AUC=float(roc_auc_score(obs.ravel(),p.ravel())))
        result[case] = dict(metrics=metrics, contrasts={
            a+'-'+b:compare(errors[a]-errors[b],.01,seed)
            for a,b in [('M2','M3'),('M3','M4'),('mean','M4'),('placebo','M4'),('M4_late','M5')]})
    return result
