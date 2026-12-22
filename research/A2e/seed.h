// Keep at most one large pooled slot. Ordinary rooms are at most 19.
// The 31 marker stores its value in the top byte of the 128-bit key.
constexpr Key mask120=(Key(1)<<120)-1;
int slot(Key k,int j) {
    if(j>=24) return 0;
    int x=(k>>(5*j))&31;
    return x==31 ? int(k>>120) : x;
}
Key erase_at(Key k,int j) {
    Key mask=(Key(1)<<(5*j))-1;
    Key high=slot(k,j)>=31 ? 0 : k&~mask120;
    return high|(k&mask)|(((k&mask120)>>5)&~mask);
}
Key insert_room(Key k,int x) {
    if (!x) return k;
    assert(0<x && x<256 && !slot(k,23));
    int j=0;
    while(slot(k,j) && slot(k,j)<x) ++j;
    Key mask=(Key(1)<<(5*j))-1;
    Key high=k&~mask120;
    if(x>=31) {assert(!high); high=Key(x)<<120; x=31;}
    return high|(k&mask)|(Key(x)<<(5*j))|((k&mask120&~mask)<<5);
}
