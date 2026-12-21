''' derived from SITools '''
import numpy as np

def compute_vectorcorr_metrics(fu1, fv1, fu2, fv2, nmatches):
  '''
  Vector correlation coefficients based on crosby, breaker, gemmill (1993)
      Input: - Ice vectors in the Arctic or Antarctic from two datasets
      Output: Vector correlation coefficients between two ice drift datasets 
  '''
  #debug: print("u1.shape ",u1.shape, flush=True)

  idx=np.where(np.isnan(fu1) | np.isnan(fv1) | np.isnan(fu2) | np.isnan(fv2))#corrected
  fu1[idx]=np.nan
  fv1[idx]=np.nan
  fu2[idx]=np.nan
  fv2[idx]=np.nan

  u_1=np.ma.masked_invalid(fu1)
  v_1=np.ma.masked_invalid(fv1)
  u_2=np.ma.masked_invalid(fu2)
  v_2=np.ma.masked_invalid(fv2)

  #variance u  covariance uv
  u1u1=np.ma.cov(u_1[:nmatches],u_1[:nmatches])[0,0]
  u1u2=np.ma.cov(u_1[:nmatches],u_2[:nmatches])[0,1]
  u2u2=np.ma.cov(u_2[:nmatches],u_2[:nmatches])[1,1]

  v1v1=np.ma.cov(v_1[:nmatches],v_1[:nmatches])[0,0]
  v1v2=np.ma.cov(v_1[:nmatches],v_2[:nmatches])[0,1]
  v2v2=np.ma.cov(v_2[:nmatches],v_2[:nmatches])[1,1]

  u1v1=np.ma.cov(u_1[:nmatches],v_1[:nmatches])[0,1]
  u1v2=np.ma.cov(u_1[:nmatches],v_2[:nmatches])[0,1]
  v1u2=np.ma.cov(u_2[:nmatches],v_1[:nmatches])[0,1]
  u2v2=np.ma.cov(u_2[:nmatches],v_2[:nmatches])[0,1]

  #debug: print("u1u2 = ",u1u1, u1u2, u2u2, flush=True)
  #debug: print("v1v2 = ",v1v1, v1v2, v2v2, flush=True)
  #debug: print("cross ",u1v1, u1v2, v1u2, u2v2, flush=True)
  #debug:   exit(0)

  f0=u1u1*(u2u2*(v1v2)**2+v2v2*(v1u2)**2)+v1v1*(u2u2*(u1v2)**2+v2v2*(u1u2)**2)+ \
          2*(u1v1*u1v2*v1u2*u2v2)+2*(u1v1*u1u2*v1v2*u2v2)

  f1=-2*(u1u1*v1u2*v1v2*u2v2)-2*(v1v1*u1u2*u1v2*u2v2) \
     -2*(u2u2*u1v1*u1v2*v1v2)-2*(v2v2*u1v1*u1u2*v1u2)

  f=f0+f1
  g=(u1u1*v1v1-u1v1**2)*(u2u2*v2v2-u2v2**2)

  #debug: print("f,g,corr",f,g,f/g, flush=True)

  corr=f/g

  return corr
