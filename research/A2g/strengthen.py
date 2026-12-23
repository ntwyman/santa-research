"""Target positive gaps, preserving both the first witness and its global LB."""
from upper import *

if __name__=='__main__':
    for arg in sys.argv[1:]:
        kind,seed,n,W,L,k,tail,free=arg.split('-')
        par=kind,*map(int,(seed,n,W,L,k,tail,free))
        spec=label(*par)
        path=OUT/('strong-'+spec+'.csv')
        if path.exists():continue
        run(*par)
        (OUT/('ub-'+spec+'.csv')).rename(path)
