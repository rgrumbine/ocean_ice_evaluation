'''
Functions to evaluate performance metrics
Robert Grumbine 25 Feb 2026
'''

from math import sqrt, pi

import numpy as np
from utility import arcdis

#r, x
def iagree(dist1, dist2, matches):
    ''' iagree(dist1, dist2, matches) -- compute the index of agreement '''
    npts = matches
    if (npts == 0):
        return 0.
    rbar = dist1.sum()
    rbar /= npts
    sr2 = (dist1*dist1).sum()
    sx2 = (dist2*dist2).sum()
    srx = (dist1*dist2).sum()
    spx = ((np.abs(dist1-rbar) + np.abs(dist2-rbar))**2).sum()
    if (spx != 0):
        ia = 1. - (sx2-2.*srx + sr2)/spx
    else:
        ia = 0.
    return ia

def correl(dist1, dist2, matches):
    ''' correl(dist1, dist2, matches) -- return intercept, slope, correlation '''
    npts = matches
    if (npts == 0):
        return 0.,0.,0.
    idx = np.where(np.isnan(dist1[:matches]) | np.isnan(dist2[:matches])  )
    dist1[idx] = np.nan
    dist2[idx] = np.nan
    f1 = np.ma.masked_invalid(dist1)
    f2 = np.ma.masked_invalid(dist2)

    sx = f1.sum()
    sy = f2.sum()
    x2 = (f1*f1).sum()
    y2 = (f2*f2).sum()
    xy = (f1*f2).sum()
    xbar = sx/npts
    ybar = sy/npts
    #sig2x = (npts*x2 - sx*sx)/npts/(npts-1)
    #sig2y = (npts*y2 - sy*sy)/npts/(npts-1)
    r = (npts*xy - sx*sy)/ sqrt( (npts*x2-sx*sx) * (npts*y2-sy*sy) )
    b = (xy - npts*xbar*ybar) / (x2 - npts*xbar*xbar)
    a = ybar - b*xbar

    # intercept, slope, correlation
    return a,b,r

def rmse(dist1, dist2, matches):
    ''' rmse(dist1, dist2, matches) returns the mean squared difference '''
    if (matches == 0):
        return 0
    idx = np.where(np.isnan(dist1[:matches]) | np.isnan(dist2[:matches])  )
    dist1[idx] = np.nan
    dist2[idx] = np.nan
    f1 = np.ma.masked_invalid(dist1)
    f2 = np.ma.masked_invalid(dist2)
    f1 -= f2
    f1 *= f1
    r = f1.sum()

    r /= matches
    r = sqrt(r)
    return r

def bias(dist1, dist2, matches):
    ''' bias(dist1, dist2, matches) returns the mean difference '''
    if (matches == 0):
        return 0
    idx = np.where(np.isnan(dist1[:matches]) | np.isnan(dist2[:matches])  )
    dist1[idx] = np.nan
    dist2[idx] = np.nan
    f1 = np.ma.masked_invalid(dist1)
    f2 = np.ma.masked_invalid(dist2)
    f1 -= f2

    r = f1.sum()
    r /= matches
    return r

def direction(dir1):
    ''' direction(dir) wraps directions to be in +-180. '''
    dir1[dir1 > 180.] -= 360.
    dir1[dir1 < -180.] += 360.
    if(dir1.max() > 180.):
      print("max too large still ",dir1.max() )
    if(dir1.min() < -180.):
      print("min too small still ",dir1.min() )

def delta_dir(d1, d2):
    ''' delta_dir(d1, d2) -- find the difference in direction between
        d1 and d2, wrapping around for |delta| > 180. '''
    if (np.isnan(d1) or np.isnan(d2)):
        return np.nan
    if (d1 >  180): d1 -= 360.
    if (d1 < -180): d1 += 360.
    if (d2 >  180): d2 -= 360.
    if (d2 < -180): d2 += 360.
    tmp = d2 - d1
    if -180 < tmp < 180:
        return tmp
    if tmp >= 180:
        return tmp - 360
    if tmp <= -180:
        return 360 + tmp
    print("should not be here, d1,d2,tmp = ",d1,d2,tmp)
    return -999.



def vectorize(dist1, dir1):
    ''' vectorize(dist, dir) returns x,y '''
    npts = len(dist1)
    idx = np.where( np.isnan(dist1) | np.isnan(dir1) )
    #debug: print("vectorize, #nans = ",len(idx[0]), idx, flush=True)
    fdist = np.ma.masked_invalid(dist1)
    fdir  = np.ma.masked_invalid(dir1)
    x = np.zeros((npts))
    y = np.zeros((npts))
    x = fdist*np.cos(fdir*pi/180.)
    y = fdist*np.sin(fdir*pi/180.)
    return x, y

def erradius(ilat1, ilon1, ilat2, ilon2, flat1, flon1, flat2, flon2, fdist, odist, nmatches):
    ''' compute error radius, allowing for fact that model buoy doesn't start
        from same location as actual buoy '''
    mean = 0.
    rms = 0.
    count = 0
    #debug: print("entered error radius", flush=True)
    for i in range(0, nmatches):
      # skip flagged values
      if (np.isnan(ilat1[i]) or np.isnan(ilat2[i]) or np.isnan(flat1[i]) or np.isnan(flat2[i]) ):
          continue
      idelta = arcdis(ilat1[i], ilon1[i], ilat2[i], ilon2[i])
      fdelta = arcdis(flat1[i], flon1[i], flat2[i], flon2[i])
      delta = abs(fdelta - idelta)
      mean += delta
      rms  += delta*delta
      count += 1

    if count > 0:
      mean /= count
      rms /= count
      rms = sqrt(rms)

    return mean, rms
