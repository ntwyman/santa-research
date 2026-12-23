// Keep at most one large pooled slot. Ordinary rooms are at most 19.
// The 31 marker stores its value in the top 13 bits of the 128-bit key.
constexpr Key mask115=(Key(1)<<115)-1;
int slot(Key k,int j) {
    if(j>=23) return 0;
    int x=(k>>(5*j))&31;
    return x==31 ? int(k>>115) : x;
}
Key erase_at(Key k,int j) {
    Key mask=(Key(1)<<(5*j))-1;
    Key high=slot(k,j)>=31 ? 0 : k&~mask115;
    return high|(k&mask)|(((k&mask115)>>5)&~mask);
}
Key insert_room(Key k,int x) {
    if (!x) return k;
    assert(0<x && x<8192 && !slot(k,22));
    int j=0;
    while(slot(k,j) && slot(k,j)<x) ++j;
    Key mask=(Key(1)<<(5*j))-1;
    Key high=k&~mask115;
    if(x>=31) {assert(!high); high=Key(x)<<115; x=31;}
    return high|(k&mask)|(Key(x)<<(5*j))|((k&mask115&~mask)<<5);
}
