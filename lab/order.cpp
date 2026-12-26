// Exact bucket search with several tie rules. Inputs are d, then sixteen tiles.
#include "pattern.hpp"
struct Set {
    array<int,5> cells;
    const unsigned char *table;
};
struct State {
    uint64_t tiles;
    array<unsigned char,16> at;
    int z,prev,depth;
};
struct Position {
    State state;
    int estimate[8];
};
vector<Set> terms;
map<string,Bytes> tables;
vector<int> adj[16];
int countReads;
long long generated;
int estimates(Position& p) {
    int best=0,j=0;
    const auto &a=p.state.at;
    for(int i=0;i<countReads;i++) {
        int h=0;
        for(int t=0;t<3;t++) {
            const auto &g=terms[j++];
            const auto &m=g.cells;
            int code=(a[m[0]]<<16)|(a[m[1]]<<12)|(a[m[2]]<<8)|(a[m[3]]<<4)|a[m[4]];
            h+=g.table[code];
        }
        p.estimate[i]=h;
        best=max(best,h);
    }
    return best;
}
void add(string spec) {
    for(int k=0;k<2;k++) {
        stringstream row(spec);
        string s;
        while(getline(row,s,',')) {
            if(!tables.count(s)) {
                string path=".work/"+s+".dense";
                auto &data=tables[s];
                ifstream in(path,ios::binary);
                if(in) {
                    data.resize(1<<20);
                    in.read((char*)data.data(),data.size());
                    assert(in);
                } else {
                    data=Pattern(s).lower;
                    ofstream(path,ios::binary).write((char*)data.data(),data.size());
                }
            }
            Set g;
            g.table=tables[s].data();
            for(int i=0;i<5;i++) g.cells[i]=cell(s[i]);
            terms.push_back(g);
        }
        for(char &c:spec) if(c!=',') c="0123456789abcde"[tr(cell(c))];
    }
    countReads+=2;
    assert(countReads<=8);
}
int rankof(const Position& p,int f,int cut,int weight) {
    int g=p.state.depth, budget=f-g;
    int score=g<=cut?100:g;
    int gap=0;
    for(int i=0;i<countReads;i++) gap+=budget-p.estimate[i];
    return score*4 + weight*gap;
}
int search(const Grid &b,int wanted,int cut,int weight,int &lost) {
    Position root{};
    State &s=root.state;
    for(int i=0;i<16;i++) {
        s.at[b[i]]=i;
        s.tiles|=(uint64_t)b[i]<<(i*4);
    }
    s.prev=-1;
    s.z=s.at[15];
    int f=estimates(root);
    vector<Position> open{root},next;
    unordered_map<uint64_t,int> seen;
    int nodes=0;
    while(true) {
        if(f==wanted) lost=nodes;
        while(!open.empty()) {
            State a=open.back().state;
            open.pop_back();
            auto [it,ok]=seen.emplace(a.tiles,a.depth);
            if(!ok && it->second<=a.depth) continue;
            it->second=a.depth;
            if(a.depth==f) {
                assert(f==wanted);
                return nodes;
            }
            nodes++;
            for(int q:adj[a.z]) if(q!=a.prev) {
                Position dest{};
                auto &child=dest.state;
                child=a;
                int t=(a.tiles>>(4*q))&15;
                child.tiles^=((uint64_t)(t^15)<<(4*q))^((uint64_t)(t^15)<<(4*a.z));
                child.at[t]=a.z;
                child.at[15]=q;
                child.prev=a.z;
                child.z=q;
                child.depth++;
                int h=estimates(dest);
                generated++;
                if(h+child.depth<=f) open.push_back(dest);
                else next.push_back(dest);
            }
        }
        f+=2;
        assert(f<=wanted);
        int j=0;
        for(int i=0;i<(int)next.size();i++) {
            auto &p=next[i];
            int h=*max_element(p.estimate,p.estimate+countReads);
            if(h+p.state.depth<=f) open.push_back(p);
            else next[j++]=p;
        }
        next.resize(j);
        stable_sort(open.begin(),open.end(),[&](const Position&a,const Position&b) {
            return rankof(a,f,cut,weight)<rankof(b,f,cut,weight);
        });
    }
}
int main(int argc,char **argv) {
    for(int i=0;i<16;i++) for(int j=0;j<16;j++) if(md(i,j)==1) adj[i].push_back(j);
    vector<pair<Grid,int>> data;
    int d;
    while(cin>>d) {
        Grid b;
        for(int &t:b) { cin>>t; t=(t+15)%16; }
        data.emplace_back(b,d);
    }
    ifstream list(argv[1]);
    string line;
    while(getline(list,line)) {
        stringstream row(line);
        int cut,weight;
        string part;
        row>>cut>>weight;
        terms.clear();
        countReads=0;
        while(row>>part) add(part);
        long long total=0,failed=0,file=0,peak=0;
        int i=0,last=10,largest=0;
        generated=0;
        for(auto &item:data) {
            int lost=0;
            int work=search(item.first,item.second,cut,weight,lost);
            failed+=lost;
            total+=work;
            file+=work;
            largest=max(work,largest);
            if(++i==last) {
                peak=max(file,peak);
                file=0;
                i=0;
                last=last==14?10:last+1;
            }
        }
        cout<<total<<" "<<failed<<" "<<largest<<" "<<peak<<" "<<generated<<" "<<line<<endl;
    }
}
