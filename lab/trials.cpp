#include "pattern.hpp"
// Evaluate any number of partitions. Each string orders the tile slots.
// Index by goals 0..14. An upper cutoff is only for censored statistics.
using U=uint64_t;
struct Reading {
    vector<string> parts;
    vector<const unsigned char*> data;
    int mode;
    int h(const Grid& pos,int z) const {
        int total=0;
        for(unsigned i=0;i<parts.size();i++) {
            auto &s=parts[i];
            int x=mode?z:0;
            for(char c:s) x=x*16+pos[cell(c)];
            total+=data[i][x];
        }
        return total;
    }
};
map<string,Bytes> store;
vector<Reading> reads;
Grid b,pos;
long long nodes,cutoff;
int wanted;
vector<int> graph[16];
int estimate(int z,int limit) {
    int result=0;
    for(auto &r:reads) {
        result=max(result,r.h(pos,z));
        if(result>limit) break;
    }
    return result;
}
bool explore(int z,int prev,int left) {
    if(estimate(z,left)>left) return false;
    if(!left || ++nodes>=cutoff) return true;
    for(int j:graph[z]) if(j!=prev) {
        int t=b[j];
        pos[t]=z;
        b[z]=t;
        if(explore(j,z,left-1)) return true;
        b[j]=t;
        pos[t]=j;
    }
    return false;
}
void add(string labels,int mode,bool mirror) {
    Reading r;
    r.mode=mode;
    stringstream input(labels);
    string s;
    while(getline(input,s,',')) {
        if(!store.count(s)) {
            string file=".work/"+s+(mode?".full":".dense");
            auto& table=store[s];
            ifstream in(file,ios::binary);
            if(in) {
                table.resize(1<<(4*(s.size()+mode)));
                in.read((char*)table.data(),table.size());
                assert(in);
            } else {
                Pattern pattern(s);
                table=mode?move(pattern.full):move(pattern.lower);
                ofstream(file,ios::binary).write((char*)table.data(),table.size());
            }
        }
        r.data.push_back(store[s].data());
        if(mirror) for(char &c:s) c="0123456789abcdef"[tr(cell(c))];
        r.parts.push_back(s);
    }
    reads.push_back(move(r));
}
int main(int argc,char**argv) {
    for(int i=0;i<16;i++) for(int j=0;j<16;j++) if(md(i,j)==1) graph[i].push_back(j);
    int mode=atoi(argv[1]);
    cutoff=atoll(argv[2]);
    vector<pair<Grid,int>> cases;
    while(cin>>wanted) {
        for(int& t:b) {cin>>t; t=(t+15)%16;}
        cases.push_back({b,wanted});
    }
    ifstream list(argv[3]);
    string line;
    while(getline(list,line)) {
        stringstream spec(line);
        string labels;
        reads.clear();
        // Resolve mirrored patterns explicitly so the lookup stays identical.
        while(spec>>labels) {
            add(labels,mode,false);
            for(char &c:labels) if(c!=',') c="0123456789abcdef"[tr(cell(c))];
            add(labels,mode,false);
        }
        long long sum=0,peak=0,hard=0,failed=0,first=0;
        double logs=0;
        int n=0;
        for(auto &item:cases) {
            b=item.first;
            wanted=item.second;
            for(int i=0;i<16;i++) pos[b[i]]=i;
            nodes=0;
            int z=pos[15],h=estimate(z,100);
            assert(h<=wanted && (wanted-h)%2==0);
            first+=h;
            for(int f=h;;f+=2) {
                long long before=nodes;
                if(explore(z,-1,f)) {
                    assert(nodes>=cutoff || f==wanted);
                    if(nodes>=cutoff) hard++;
                    failed+=before;
                    break;
                }
            }
            sum+=nodes;
            peak=max(peak,nodes);
            logs+=log(nodes+1);
            n++;
        }
        cout<<sum<<" "<<peak<<" "<<hard<<" "<<failed<<" "<<first*1./n<<" "<<exp(logs/n)<<" "<<line<<endl;
    }
}
