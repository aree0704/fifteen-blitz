// Score every five-square group, including disconnected ones. Contract all
// zero-cost edges first. A vertex is a placement and a free blank component.
#include "pattern.hpp"
using Link=array<int,2>;
struct Vertex {
    int code,begin;
};
int main() {
    constexpr int n=1<<20;
    vector<Vertex> graph;
    vector<int> index(16*n,-1),edges,valid;
    vector<int> adj[16];
    for(int i=0;i<16;i++) for(int j=0;j<16;j++) if(md(i,j)==1) adj[i].push_back(j);
    for(int x=0;x<n;x++) {
        int taken=0;
        for(int w=1;w<n;w*=16) taken|=1<<(x/w%16);
        if(__builtin_popcount(taken)!=5) continue;
        valid.push_back(x);
        for(int z=0;z<16;z++) if(!(taken>>z&1)) {
            int id=graph.size();
            graph.push_back({x,(int)edges.size()});
            int front=1<<z;
            while(front) {
                int p=__builtin_ctz(front);
                front^=1<<p;
                if(taken>>p&1) continue;
                taken|=1<<p;
                index[x+n*p]=id;
                for(int q:adj[p]) {
                    int w=1;
                    while(w<n && x/w%16!=q) w*=16;
                    if(w==n) front|=1<<q;
                    else edges.push_back(x+(p-q)*w+q*n);
                }
            }
        }
    }
    for(int &e:edges) {
        e=index[e];
        assert(e>=0);
    }
    cerr<<graph.size()<<" vertices "<<edges.size()<<" directed edges"<<endl;
    vector<int> todo(graph.size());
    graph.push_back({0,(int)edges.size()});
    vector<Grid> sample;
    mt19937 gen(91283);
    Grid perm;
    iota(perm.begin(),perm.end(),0);
    for(int i=0;i<4096;i++) {
        shuffle(perm.begin(),perm.end(),gen);
        int inv=0;
        for(int a=0;a<16;a++) for(int b=0;b<a;b++) inv+=perm[a]<perm[b];
        if((inv+md(perm[15],15))%2) swap(perm[0],perm[1]);
        sample.push_back(perm);
    }
    vector<Bytes> stats(1<<15);
    vector<int> masks;
    for(int mask=0;mask<32768;mask++) if(__builtin_popcount(mask)==5) {
        int mirror=0,goal=0;
        Grid order;
        int k=0;
        for(int i=0;i<15;i++) if(mask>>i&1) {
            mirror|=1<<tr(i);
            order[k++]=i;
            goal=16*goal+i;
        }
        masks.push_back(mask);
        if(mirror<mask) continue;
        Bytes dist(todo.size(),255),lower(n,255);
        todo[0]=index[goal+n*15];
        dist[todo[0]]=0;
        int end=1;
        for(int i=0;i<end;i++) {
            int v=todo[i];
            int x=graph[v].code;
            lower[x]=min(lower[x],dist[v]);
            for(int j=graph[v].begin;j<graph[v+1].begin;j++) {
                int a=edges[j];
                if(dist[a]==255) {
                    todo[end++]=a;
                    dist[a]=dist[v]+1;
                }
            }
        }
        assert(end==(int)todo.size());
        for(auto &p:sample) {
            int x=0,y=0;
            for(int j=0;j<5;j++) {
                x=x*16+p[order[j]];
                y=y*16+tr(p[tr(order[j])]);
            }
            stats[mask].push_back(lower[x]);
            if(mirror!=mask) stats[mirror].push_back(lower[y]);
        }
        if(mask==0x2f) {
            ifstream in(".work/01235.dense",ios::binary);
            Bytes base(n);
            if(in.read((char*)base.data(),n)) assert(base==lower);
        }
        if(masks.size()%50==0) cerr<<masks.size()<<endl;
    }
    auto reflect=[](int x) {
        int r=0;
        for(int i=0;i<15;i++) if(x>>i&1) r|=1<<tr(i);
        return r;
    };
    auto name=[](int x) {
        string s;
        for(int i=0;i<15;i++) if(x>>i&1) s+="0123456789abcde"[i];
        return s;
    };
    for(int a:masks) if(a&1) for(int b:masks) if(!(a&b)) {
        int c=32767-a-b;
        if(b>c) continue;
        int x=reflect(a),y=reflect(b),z=reflect(c);
        if(a>x || (a==x && b>min(y,z))) continue;
        long long total=0;
        auto &aa=stats[a],&bb=stats[b],&cc=stats[c];
        auto &xx=stats[x],&yy=stats[y],&zz=stats[z];
        for(int j=0;j<(int)sample.size();j++)
            total+=max(aa[j]+bb[j]+cc[j],xx[j]+yy[j]+zz[j]);
        cout<<total<<" "<<name(a)<<","<<name(b)<<","<<name(c)<<"\n";
    }
}
