#pragma once
#include <bits/stdc++.h>
using namespace std;
using Bytes=vector<unsigned char>;
using Grid=array<int,16>;
inline int md(int a,int b) {
    return abs(a/4-b/4)+abs(a%4-b%4);
}
inline int tr(int a) { return a%4*4+a/4; }
inline int cell(char c) { return c>='a'?c-'a'+10:c-'0'; }
inline int encode(const string& s) {
    int n=0;
    for(char c:s) n=n*16+cell(c);
    return n;
}
inline int manhattan(int s,int goal,int k) {
    int h=0;
    for(int i=0;i<k;i++,s/=16,goal/=16) h+=md(s%16,goal%16);
    return h;
}
struct Pattern {
    int k,goal,n,home;
    Bytes full,lower;
    vector<int> adj[16];
    Pattern(string name,int blank=15,bool check=false):k(name.size()),goal(encode(name)),
        n(1<<(4*k)),home(blank*n+goal),full(n*16,255),lower(n,255) {
        for(int i=0;i<16;i++) for(int j=0;j<16;j++) if(md(i,j)==1) adj[i].push_back(j);
        deque<int> todo{home};
        full[home]=0;
        while(!todo.empty()) {
            int a=todo.front();
            todo.pop_front();
            int h=full[a];
            edges(a,[&](int b,int fee){
                if(full[b]>h+fee) {
                    full[b]=h+fee;
                    if(fee) todo.push_back(b);
                    else todo.push_front(b);
                }
            });
        }
        for(int a=0;a<16*n;a++) if(full[a]!=255) {
            lower[a%n]=min(lower[a%n],full[a]);
            if(check) edges(a,[&](int b,int fee){ assert(full[b]<=full[a]+fee); });
        }
        if(check) {
            assert(full[home]==0);
            int count=0,expected=1;
            for(int j=0;j<k;j++) expected*=16-j;
            for(int s=0;s<n;s++) if(lower[s]!=255) {
                count++;
                int m=manhattan(s,goal,k);
                assert(lower[s]>=m && (lower[s]-m)%2==0);
                for(int z=0;z<16;z++) assert(lower[s]<=full[z*n+s]);
            }
            assert(count==expected);
        }
    }
    template<class F> void edges(int a,F act) {
        int z=a/n;
        for(int p:adj[z]) {
            int weight=1;
            while(weight<n && (a/weight)%16!=p) weight*=16;
            act(a%n+p*n+(weight==n?0:(z-p)*weight),weight!=n);
        }
    }
};
