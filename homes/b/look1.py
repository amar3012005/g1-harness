import numpy as np
def run(bot):
    w=bot.where(); bot.note(w)
    r=bot.camera("eyes",step=2); p=np.asarray(r['picture']); q=r['points']
    bot.note(p.shape)
    q=np.asarray(q)
    for z in (.7,.9,1.1,1.3):
        m=np.isfinite(q[...,0])&(abs(q[...,2]-z)<.01)&(q[...,0]<2.5)
        a=q[m]; o=a[np.argsort(a[:,1])][::max(1,len(a)//45)]
        bot.note((z,[(round(float(x[0]),2),round(float(x[1]),2)) for x in o],[p[m][i].astype(int).tolist() for i in np.argsort(a[:,1])[::max(1,len(a)//45)]][:14]))
    bot.note([(k,v) for k,v in bot.joints().items() if 'right' in k and any(s in k for s in('shoulder','elbow','wrist'))])
