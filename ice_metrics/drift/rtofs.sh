#!/bin/sh

set -xe

source $HOME/env3.12/bin/activate
export PYTHONPATH=$PYTHONPATH:$HOME/rgops/mmablib/py

export EXDIR=$HOME/rgdev/ocean_ice_evaluation/ice_metrics/drift/
export OUTDIR=$HOME/noscrub/rtofs.scored/
export INDIR=$HOME/noscrub/devdrift/
#export OUTDIR=$HOME/stream.score/
#export BUOYDIR=$HOME/iabp/website.20260415
export BUOYDIR=$HOME/noscrub/verification/iabp/20261105

if [ ! -d $OUTDIR ] ; then
  mkdir $OUTDIR
fi
if [ ! -d $INDIR ] ; then
  echo no drift model input directory $INDIR
  exit 1
fi
if [ ! -d $BUOYDIR ] ; then
  echo no buoy info directory $BUOYDIR
  exit 1
fi

#set -x
pid=$$
mkdir -p /lfs/h2/emc/ptmp/wx21rg/stm.$pid
cd /lfs/h2/emc/ptmp/wx21rg/stm.$pid

tag=20261020
#set -x
# need to have run filter.sh from iabp directory
while [ $tag -le 20261028 ]
do
  date
  if [ ! -d $OUTDIR/$tag ] ; then
    echo $tag
    mkdir -p $OUTDIR/$tag

    #time python3 $EXDIR/match2.py $tag 16 $INDIR $OUTDIR/$tag $BUOYDIR/*.out 
    time python3 $EXDIR/idelta.py $tag 8 $INDIR $OUTDIR/$tag $BUOYDIR/*.out 

  fi

  echo zzz now for evals.py
  if [ ! -f $OUTDIR/$tag/${tag}.out ] ; then
    for hh in 24 48 72 96 120 144 168 192 
    do
      grep " $hh " $OUTDIR/$tag/fcst.* | cut -f2-90 -d: > $hh
      python3 $EXDIR/evals.py $hh >> $OUTDIR/$tag/${tag}.out
      mv distance$hh.png $OUTDIR/$tag/dist.$tag.$hh.png
    done
  fi

  tag=`expr $tag + 1`
  tag=`$HOME/bin/dtgfix3 $tag`
done

#rm -r /lfs/h2/emc/ptmp/wx21rg/stm.$pid
