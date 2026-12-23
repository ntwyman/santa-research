"""Generalise only L and W. The primary (100,3) series uses the original source."""
from pathlib import Path

text=Path('research/A2e/road.cpp').read_text()
def patch(old,new,n=1):
    global text
    assert text.count(old)==n,old
    text=text.replace(old,new)
patch('using H=', '''const int W=stoi(getenv("SIZE_W"));
const int F=1+stoi(getenv("LOAD_L"));
using H=''')
patch('int n, band, first=4;', 'int n, band, first=F;')
patch('assert(4<=first && first<=300004);','assert(1<=first && first<=11 && 90<=W && W<=110 && W%5==0);')
patch('x<=100 &&','x<=W &&')
patch('s+=100*rise','s+=W*rise')
patch('100*(z/5)','W*(z/5)',2)
patch('100*e+q.slack','W*e+q.slack',2)
patch('x!=20 &&','x!=W/5 &&')
patch('insert_room(opened,20-x)','insert_room(opened,W/5-x)')
Path('/tmp/road.cpp').write_text(text)
