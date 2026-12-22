set -e
cd /tmp && cp /work/*.cpp /tmp/
clang++ -O3 -std=c++17 levels_partial.cpp -o lp
clang++ -O3 -std=c++17 levels_orig.cpp -o lo
# sanity: identical final answer on 1k prefix
python3 -c "
c=open('/work/full.txt').read().split()[1:]
for m in (100,1000):
  open('/tmp/p%d.txt'%m,'w').write(str(m)+'\n'+' '.join(c[:m])+'\n')"
for m in 100 1000; do echo "orig $m: $(./lo 512 4 4 < p$m.txt)  partial: $(./lp 512 4 4 0 100000 < p$m.txt | tail -1)"; done
