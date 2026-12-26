#include "../lab/pattern.hpp"

// The public description fixes the kind of search, but not its partitions.
string parts[]={"01245","367ab","89cde"};
Bytes pdb[3];
int bound(const Grid& b) {
    int p[16];
    for(int i=0;i<16;i++) if(b[i]) p[b[i]-1]=i;
    int first=0,second=0;
    for(int i=0;i<3;i++) {
        int a=0,c=0;
        for(char id:parts[i]) {
            int t=cell(id);
            a=a*16+p[t];
            c=c*16+tr(p[tr(t)]);
        }
        first+=pdb[i][a];
        second+=pdb[i][c];
    }
    return max(first,second);
}
struct Node {
    Grid board;
    int g,z,prev;
};
uint64_t compact(const Grid& b) {
    uint64_t x=0;
    for(int t:b) x=x*16+t;
    return x;
}
pair<int,int> solve(Grid b,int h) {
    vector<Node> bucket[90][90];
    unordered_map<uint64_t,int> seen;
    bucket[h][0].push_back({b,0,int(find(b.begin(),b.end(),0)-b.begin()),-1});
    int opened=0;
    for(int f=h;f<=60;f+=2) {
        for(;;) {
            int i=0;
            while(i<=80 && bucket[f][i].empty()) i++;
            if(i>80) break;
            Node a=bucket[f][i].back();
            bucket[f][i].pop_back();
            if(a.g==f) return {f,opened};
            auto [it,ok]=seen.emplace(compact(a.board),a.g);
            if(!ok && it->second<=a.g) continue;
            it->second=a.g;
            if(++opened>16000) return {-1,opened};
            for(int j=0;j<16;j++) if(j!=a.prev && md(j,a.z)==1) {
                swap(a.board[j],a.board[a.z]);
                int g=a.g+1, cost=max(f,g+bound(a.board));
                if(cost<=60) bucket[cost][g<=6?0:80-g].push_back({a.board,g,j,a.z});
                swap(a.board[j],a.board[a.z]);
            }
        }
    }
    return {-1,opened};
}
int main() {
    for(int i=0;i<3;i++) pdb[i]=Pattern(parts[i]).lower;
    Grid b;
    char op;
    while(cin>>op) {
        for(int &x:b) cin>>x;
        int h=bound(b);
        if(op=='h') cout<<h<<endl;
        else {
            auto [d,w]=solve(b,h);
            cout<<d<<" "<<w<<endl;
        }
    }
}
