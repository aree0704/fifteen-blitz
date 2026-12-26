#include "pattern.hpp"

// Independent spot check: Dijkstra from a fixed placement with all blank
// choices, stopping at the specified goal including its blank.
int verify(const Pattern &p,int start) {
    using Item=pair<int,int>;
    priority_queue<Item,vector<Item>,greater<Item>> queue;
    unordered_set<int> visited;
    for(int z=0;z<16;z++) if(p.full[start+p.n*z]!=255)
        queue.emplace(0,start*16+z);
    while(!queue.empty()) {
        auto [h,state]=queue.top();
        queue.pop();
        if(!visited.insert(state).second) continue;
        int z=state%16, x=state/16;
        if(x==p.goal && z==p.home/p.n) return h;
        for(int d:{1,-1,4,-4}) {
            int t=z+d;
            if(t<0 || t>=16 || abs(z%4-t%4)>1) continue;
            int nx=x,c=0;
            for(int j=0;j<p.k;j++) if(((x>>(4*j))&15)==t) {
                nx^=(t^z)<<(4*j);
                c++;
            }
            queue.emplace(h+c,nx*16+t);
        }
    }
    abort();
}
void write(string path,const Bytes& values) {
    ofstream(path,ios::binary).write((const char*)values.data(),values.size());
}
int main(int argc,char**argv) {
    for(int i=1;i<argc;i++) {
        string name=argv[i], prefix=".work/"+name;
        Pattern p(name,15,true);
        Bytes compact,delta(p.n);
        int histogram[64]={}, spots=0;
        for(int x=0;x<p.n;x++) if(p.lower[x]!=255) {
            int m=manhattan(x,p.goal,p.k),extra=(p.lower[x]-m)/2;
            histogram[extra]++;
            compact.push_back(extra);
            delta[x]=extra;
            if(p.lower[x]>=7 && p.lower[x]<=10 && (x*13003u)%101==1 && spots<8) {
                assert(verify(p,x)==p.lower[x]);
                spots++;
            }
        }
        write(prefix+".dense",p.lower);
        write(prefix+".compact",compact);
        write(prefix+".delta",delta);
        // Worst single-slide changes over distinct positions. The blank can
        // be any unoccupied neighbor, including a different component.
        int maxChange=0,maxExcess=0,maxBudget=0;
        for(int x=0;x<p.n;x++) if(p.lower[x]!=255) {
            for(int shift=0;shift<4*p.k;shift+=4) {
                int cell=(x>>shift)&15;
                for(int q:p.adj[cell]) {
                    int y=x^((q^cell)<<shift);
                    if(p.lower[y]==255) continue;
                    int increase=int(p.lower[y])-p.lower[x];
                    maxChange=max(maxChange,increase);
                    maxExcess=max(maxExcess,int(delta[y])-delta[x]);
                    maxBudget=max(maxBudget,(increase+1)/2);
                }
            }
        }
        cout<<"max slide, excess, budget "<<maxChange<<" "<<maxExcess<<" "<<maxBudget<<" ";
        cout<<name<<" size "<<compact.size()<<" verified "<<spots<<" extra";
        for(int c:histogram) if(c) cout<<" "<<c;
        cout<<endl;
    }
}
