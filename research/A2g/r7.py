"""Instrument tools/r7 without changing its transitions or trim."""
from pathlib import Path
import sys
from data import *

def build():
    text=Path('tools/r7/levels.cpp').read_text()
    # Incoming fits and openings each use one source layer. There are at
    # most six far returns (two from zero credit on an uncovered two).
    # Maximum size 22*(32768+4)+6 < 2^20. Keep equality and order unchanged.
    text=text.replace('64*(width+8)','32*(width+8)-256')
    text=text.replace('#include <algorithm>','#include <algorithm>\n#include <fstream>\n#include <ctime>\n#include <string>')
    text=text.replace(' for(int i=n-1;i>=0;i--){','''
 assert(k==32768 && threshold==5 && charge==5);
 string path(getenv("SAVE"));
 int count=0;
 long long mass=0;
 {
  ifstream f(path,ios::binary);
  if(f){
    int size;
    f>>count>>size>>slack>>mass>>base;
    assert(0<count && count<n && size==n && f.get()=='\\n');
    f.read((char*)far.data(),sizeof(far));
    for(auto &l:cur){
      int len;
      f.read((char*)&len,sizeof(len));
      assert(0<=len && len<=k+4);
      l.states.resize(len);
      f.read((char*)l.states.data(),len*sizeof(State));
    }
    assert(f && f.peek()==EOF);
  }
 }
 auto save=[&](){
    ofstream f(path+".tmp",ios::binary);
    f<<count<<" "<<n<<" "<<slack<<" "<<mass<<" "<<base<<"\\n";
    f.write((char*)far.data(),sizeof(far));
    for(auto &l:cur){
      int len=l.states.size();
      f.write((char*)&len,sizeof(len));
      f.write((char*)l.states.data(),len*sizeof(State));
    }
    f.close(); assert(f);
    assert(rename((path+".tmp").c_str(),path.c_str())==0);
 };
 for(int i=n-1-count;i>=0;i--){''')
    # Compute unit weights here. Apply terminal surcharge per class at outputs.
    text=text.replace('u=i?1:4','u=1').replace('if(rise)base+=i+4;','mass+=c[i]; base+=(mass+99)/100;')
    text=text[:text.index(' cur.swap(next);')]+'''
 cur.swap(next);
 ++count;
 if(count%1000==0 || !i || count<=16){
   cout<<count<<" "<<base<<" "<<((mass+99)/100);
   for(int e=0;e<6;e++){
      int a=INF;
      if(e==5){for(auto &r:far)a=min(a,r.cost);}
      else for(auto &r:cur[e].states)a=min(a,r.cost);
      cout<<" "<<a;
   }
   cout<<" "<<clock()<<endl;
 }
 if(count%100==0 && i && double(clock())/CLOCKS_PER_SEC>=180){save();break;}
 }
 cout<<"end "<<count<<" "<<CLOCKS_PER_SEC<<endl;
}
'''
    assert 'save();' in text and 'int count=0' in text and 'base+=i' not in text
    Path('/tmp/r7.cpp').write_text(text)


def solve(s,name):
    import os
    os.environ['SAVE']=str(OUT/(name+'.bin'))
    output,stats=timed(['/tmp/r7','32768','5','5'],raw_input(s))
    rows=output.splitlines()
    _,end,ticks=rows.pop().split()
    prices={}
    for line in rows:
        m,base,bins,*a=map(int,line.split())
        time=a.pop()/int(ticks)
        values=[base+L*bins+min(x+L*e for e,x in enumerate(a)) for L in (0,1,3,10)]
        prices[m]=(values,time)
    return prices,int(end),stats


if __name__=='__main__':
    if sys.argv[1]=='build':
        build()
    elif sys.argv[1]=='test':
        from tiny import tests
        tests()
    else:
        kind,seed,n=sys.argv[1:]
        seed,n=int(seed),int(n)
        name=f'r7-{kind}-{seed}-{n}'
        path=OUT/(name+'.csv')
        start=0
        if path.exists():
            with path.open() as f: start=int(list(csv.DictReader(f))[-1]['end'])
        assert start<n
        s=draw(kind,seed,n)
        prices,end,stats=solve(s,name)
        assert start<end<=n
        for m in STOPS:
            if start<m<=end:
                vals,elapsed=prices[m]
                assert draw(kind,seed,m)==s[-m:]
                record(OUT/(name+'-values.csv'),dict(kind=kind,seed=seed,n=m,sha=digest(raw_input(s[-m:])),
                       L0=vals[0],L1=vals[1],L3=vals[2],L10=vals[3],cpu_batch=round(elapsed,6)))
        record(path,dict(kind=kind,seed=seed,n=n,start=start,end=end,**stats))
