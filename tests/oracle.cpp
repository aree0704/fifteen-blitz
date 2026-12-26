#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;

// Full blank position in the low digit. A component of adjacent unnamed
// squares can be explored at the same cost, with one paid edge per tile slide.
vector<int> edge[16];
struct Group {
    vector<int> ids;
    vector<uint8_t> dist;
    Group(initializer_list<int> tiles) : ids(tiles), dist(16u << (4*ids.size()), 255) {
        string path = ".work/oracle-" + to_string(ids.front());
        if (ifstream(path, ios::binary).read((char*)dist.data(),dist.size())) return;
        int start = 15, shift = 4;
        for(int t : ids) {
            start += (t-1) << shift;
            shift += 4;
        }
        vector<int> layer{start};
        dist[start]=0;
        for(int cost=0; !layer.empty(); ++cost) {
            vector<int> more;
            for(size_t i=0; i<layer.size(); ++i) {
                int s=layer[i], z=s%16;
                if(dist[s]!=cost) continue;
                for(int p:edge[z]) {
                    int d=4;
                    while(d<shift && ((s>>d)&15)!=p) d+=4;
                    if(d==shift) {
                        int q=s-z+p;
                        if(dist[q]>cost) {
                            dist[q]=cost;
                            layer.push_back(q);
                        }
                    } else {
                        int q=s+(z-p)*((1<<d)-1);
                        if(dist[q]>cost+1) {
                            dist[q]=cost+1;
                            more.push_back(q);
                        }
                    }
                }
            }
            layer.swap(more);
        }
        ofstream(path,ios::binary).write((char*)dist.data(),dist.size());
    }
};
vector<Group> groups;
int board[16], slot[16], flip[16], reflected[16], moves[100];
int estimate(int z, int* where) {
    int h=0;
    for(auto &g:groups) {
        int code=0;
        for(auto it=g.ids.rbegin(); it!=g.ids.rend(); ++it)
            code=16*code+where[*it];
        h+=g.dist[16*code+z];
    }
    return h;
}
bool visit(int z, int prev, int left) {
    if(estimate(z,slot)>left || estimate(flip[z],reflected)>left) return false;
    if(!left) return true;
    for(int p:edge[z]) if(p!=prev) {
        int t=board[p], u=flip[t-1]+1;
        board[z]=t;
        slot[t]=z;
        reflected[u]=flip[z];
        if(visit(p,z,left-1)) {
            moves[left]=p;
            return true;
        }
        slot[t]=p;
        reflected[u]=flip[p];
        board[p]=t;
    }
    return false;
}
int main() {
    for(int i=0;i<16;i++) {
        flip[i]=i/4+i%4*4;
        for(int j=0;j<16;j++) if(abs(i/4-j/4)+abs(i%4-j%4)==1)
            edge[i].push_back(j);
    }
    groups.emplace_back(initializer_list<int>{1,2,3,5,6,7});
    groups.emplace_back(initializer_list<int>{9,10,11,13,14,15});
    groups.emplace_back(initializer_list<int>{4,8,12});
    int orig[16];
    while(cin>>orig[0]) {
        for(int i=1;i<16;i++) cin>>orig[i];
        copy(orig,orig+16,board);
        for(int i=0;i<16;i++) {
            slot[board[i]]=i;
            if(board[i]) reflected[flip[board[i]-1]+1]=flip[i];
        }
        int z=slot[0], d=estimate(z,slot);
        while(!visit(z,-1,d)) d+=2;
        for(int i=d;i;i--) {
            int p=moves[i];
            assert(find(edge[z].begin(),edge[z].end(),p)!=edge[z].end());
            swap(orig[z],orig[p]);
            z=p;
        }
        for(int i=0;i<16;i++) assert(orig[i]==(i+1)%16);
        cout<<d<<endl;
    }
}
