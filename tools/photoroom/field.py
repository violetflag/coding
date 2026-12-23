"""saved fire frames -> one field (a frame, or the mean of many) as npz with S,T,lo,h. usage: field.py <dir> out.npz [first last step]"""
import sys,glob,numpy as np
def load(d,k,g=None):
    g=g or np.load(d+'/grid.npz'); n=g['n']; z=np.load(f'{d}/{k}.npz'); S=np.zeros(int(np.prod(n)),np.float32); T=S.copy(); S[z['i']]=z['s']/255.; T[z['i']]=z['t']/255.; return S.reshape(n),T.reshape(n)
if __name__=='__main__':
    d,out=sys.argv[1:3]; g=np.load(d+'/grid.npz'); ks=[f'{int(sys.argv[3]):04d}_1'] if len(sys.argv)<5 else [f'{i:04d}_1' for i in range(*map(int,sys.argv[3:6]))]; S=T=0
    for k in ks: a,b=load(d,k,g); S=S+a; T=T+a*b
    np.savez(out,S=S/len(ks),T=np.where(S>0,T/np.maximum(S,1e-9),0),lo=g['lo'],h=g['h'])
