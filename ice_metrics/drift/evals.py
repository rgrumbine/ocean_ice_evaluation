'''
evals.py -- compute performance metrics on a file of matched forecasts and observ ations
  index of agreement
  intercept and slope of best fit line between obsd and fcst distances
  correlation between obsd and fcst
  mean and rms distance error
  mean and rms direction error
  mean and rms error radius (10 Mar 2026 -- this looks wonky compared to distance errors RG)
'''
import sys
from math import sqrt

import numpy as np
import matplotlib
import matplotlib.pyplot as plt

from scores import *
from vcc import *

ifcststart_lat = 2
ifcststart_lon = 3
ifcstfin_lat = 4
ifcstfin_lon = 5

ifcstdist = 6
ifcstdir  = 7

iobsstart_lat = 8
iobsstart_lon = 9
iobsfin_lat   = 10
iobsfin_lon   = 11

iobsdist = 12
iobsdir  = 13

npts = 900000
tmpdir = np.zeros((npts))

fcstdist = np.zeros((npts))
fcstdir  = np.zeros((npts))
obsdist  = np.zeros((npts))
obsdir   = np.zeros((npts))
fcstilat = np.zeros((npts))
fcstilon = np.zeros((npts))
fcstflat = np.zeros((npts))
fcstflon = np.zeros((npts))
obsilat  = np.zeros((npts))
obsilon  = np.zeros((npts))
obsflat  = np.zeros((npts))
obsflon  = np.zeros((npts))

i = 0
hh = int(sys.argv[1]) #file name is the hour being verified

with open(sys.argv[1],"r",encoding='utf-8') as fin:
    for line in fin:
        words = line.split()
        if (float(words[iobsdist]) == 0 or float(words[iobsfin_lat]) < 40 or
            float(words[iobsstart_lat]) < 40 ):
          #debug: print("nanning a matchup ",i)
          #debug: print(float(words[ifcstdist]), float(words[iobsdist]),
          #             float(words[iobsstart_lat]),
          #             float(words[iobsfin_lat]) )
          fcstdist[i] = np.nan
          fcstdir[i]  = np.nan
          obsdist[i]  = np.nan
          obsdir[i]   = np.nan

          fcstilat[i] = np.nan
          fcstilon[i] = np.nan
          fcstflat[i] = np.nan
          fcstflon[i] = np.nan
          obsilat[i] = np.nan
          obsilon[i] = np.nan
          obsflat[i] = np.nan
          obsflon[i] = np.nan
        else:
         fcstdist[i] = float(words[ifcstdist])
         fcstdir[i]  = float(words[ifcstdir])
         obsdist[i]  = float(words[iobsdist])
         obsdir[i]   = float(words[iobsdir])

         fcstilat[i] = float(words[ifcststart_lat])
         fcstilon[i] = float(words[ifcststart_lon])
         fcstflat[i] = float(words[ifcstfin_lat])
         fcstflon[i] = float(words[ifcstfin_lon])
         obsilat[i] = float(words[iobsstart_lat])
         obsilon[i] = float(words[iobsstart_lon])
         obsflat[i] = float(words[iobsfin_lat])
         obsflon[i] = float(words[iobsfin_lon])

        i += 1
nmatches = i

#----------------------------------------------------------
# Now score with the observed versus forecast drift
ia    = iagree(fcstdist, obsdist, nmatches)
a,b,r = correl(fcstdist, obsdist, nmatches)
rms   = rmse(fcstdist, obsdist, nmatches)
mean  = bias(fcstdist, obsdist, nmatches)
errad, erradrms = erradius(fcstilat, fcstilon, obsilat, obsilon, fcstflat, fcstflon,
                             obsflat, obsflon, fcstdist, obsdist, nmatches)

# RG: computing on/with bearings:
meandir = 0
rmsdir  = 0
count_nans = 0
for i in range(0,nmatches):
  x = delta_dir(obsdir[i], fcstdir[i])
  if (not np.isnan(x)):
    tmpdir[i] = x
  else:
    tmpdir[i] = 0
    count_nans += 1
meandir = tmpdir.sum()/(nmatches-count_nans)
rmsdir  = sqrt( (tmpdir*tmpdir).sum() / (nmatches-count_nans) )
#debug: print("direction nans ",count_nans, flush=True)

# Crosby Breaker Gemmill 1993 Vector correlation
u1,v1 = vectorize(fcstdist, fcstdir)
u2,v2 = vectorize(obsdist, obsdir)
vcc = compute_vectorcorr_metrics(u1, v1, u2, v2, nmatches)
#debug: print("vcc ",vcc)

print(' ',f"{hh:03d}", f"{nmatches:5d}", f"{vcc:.3f}", f"{a:7.3f}", f"{b:6.3f}", f"{r:6.3f}", \
        f"{mean:7.3f}", f"{rms:7.3f}", f"{meandir:7.3f}", f"{rmsdir:7.3f}", \
        f"{errad:7.3f}", f"{erradrms:7.3f}")

#----------------------------------------------------------
#lmax = max(fcstdist.max(), obsdist.max() )
lmax = max(np.nanmax(fcstdist), np.nanmax(obsdist) )

matplotlib.use('Agg')

markersize = 4
fig,ax = plt.subplots()
plt.scatter(fcstdist,obsdist,s = markersize)
plt.ylim(0,lmax)
plt.xlim(0,lmax)
ax.set(xlabel='forecast distance', ylabel='observed distance')
ax.grid()
plt.title(sys.argv[1])
plt.savefig('distance'+sys.argv[1]+'.png')
plt.close()
#--------------------------------------------------------
# Buoy position deltas
#debug: print('fcstflat max',fcstflat.max(), flush=True )
#debug: print('obsflat max',obsflat.max(), flush=True )

fdlat = fcstflat - fcstilat
fdlon = fcstflon - fcstilon
odlat = obsflat - obsilat
odlon = obsflon - obsilon
fdlon[fdlon > 360 ] -= 360
odlon[odlon > 360 ] -= 360
fdlon[fdlon < -360 ] += 360
odlon[odlon < -360 ] += 360

ddlat = fdlat - odlat
ddlon = fdlon - odlon
ddlon[ddlon > 360] -= 360
ddlon[ddlon < -360] += 360

fig,ax = plt.subplots()
markersize = 4
plt.scatter(ddlon, ddlat, s = markersize)
ax.set(xlabel='ddlon', ylabel='ddlat')
ax.grid()
plt.title('delta of fcst delta lat,lon vs. obs delta lat,lon')
plt.savefig('ddelta'+sys.argv[1]+'.png')
