// Second implementation of the three-block check. C++17, no libraries.
// Use explicit middle subsets, uncolored recursion, and substitution of
// the last variable in each constraint. The order of the rows can differ.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
using List = vector<int>;
using Row = array<long long,13>;

// Would it be possible, by containment alone, for p to have smaller step?
bool smaller(const List& p, const List& q) {
    for (size_t i=1; i<p.size(); ++i)
        for (size_t j=1; j<q.size(); ++j)
            if (p[i-1] <= q[j-1] && p[i] >= q[j]) return false;
    return true;
}

struct Search {
    int t;
    vector<List> vertices;
    vector<vector<unsigned char>> edge;
    List chosen;
    long long points=0, steps=0;

    // u[i] is the coefficient vector of position i in free variables.
    // The common normalization of all positions does not affect equality.
    void check() {
        array<Row,13> u{};
        for (int i=0; i<t; ++i) u[i][i]=1;
        for (int id: chosen) {
            const List& p=vertices[id];
            for (size_t h=2; h<p.size(); ++h) {
                Row r{};
                for (int i=0; i<t; ++i)
                    r[i]=u[p[h]][i]+u[p[h-2]][i]-2*u[p[h-1]][i];
                int j=t-1;
                while (j>=0 && !r[j]) --j;
                if (j<0) continue;
                // All entries of u are <= 10^8 in magnitude on entry.
                // Thus |r[l]| <= 4*10^8 and each update is <= 8*10^16.
                long long factor=0;
                for (int i=0; i<t; ++i) {
                    const auto v=u[i][j];
                    for (int l=0; l<t; ++l) {
                        u[i][l]=r[j]*u[i][l]-v*r[l];
                        factor=gcd(factor,u[i][l]);
                    }
                }
                for (int i=0; i<t; ++i) for (int l=0; l<t; ++l) {
                    if (factor>1) u[i][l]/=factor;
                    if (abs(u[i][l])>100000000LL)
                        throw runtime_error("coefficient too large");
                }
            }
        }
        for (int i=0; i<t; ++i) for (int j=0; j<i; ++j)
            if (u[i]==u[j]) { ++points; return; }
        vector<Row> differences;
        for (int id: chosen) {
            const List& p=vertices[id];
            Row d{};
            for (int l=0; l<t; ++l)
                d[l]=u[p.back()][l]-u[p[p.size()-2]][l];
            for (const auto& e: differences)
                if (e==d) { ++steps; return; }
            differences.push_back(d);
        }
        throw runtime_error("unresolved family");
    }

    void visit(const List& pool, size_t needed) {
        if (needed==0) { check(); return; }
        for (size_t j=0; j+needed<=pool.size(); ++j) {
            int v=pool[j];
            chosen.push_back(v);
            List next;
            if (needed>1) for (size_t w=j+1; w<pool.size(); ++w)
                if (edge[v][pool[w]]) next.push_back(pool[w]);
            visit(next,needed-1);
            chosen.pop_back();
        }
    }

    void run(int a, int b, int c) {
        t=a+b+c;
        for (int mask=1; mask<(1<<b); ++mask)
            for (int x=0; x<a; ++x) for (int z=t-c; z<t; ++z) {
                List p{x};
                for (int i=0; i<b; ++i)
                    if (mask & (1<<i)) p.push_back(i+a);
                p.push_back(z);
                vertices.push_back(p);
            }
        int n=static_cast<int>(vertices.size());
        edge.assign(n,vector<unsigned char>(n));
        List degree(n);
        for (int i=0; i<n; ++i) for (int j=0; j<i; ++j) {
            if (smaller(vertices[i],vertices[j]) ||
                smaller(vertices[j],vertices[i])) {
                edge[i][j]=edge[j][i]=1;
                ++degree[i]; ++degree[j];
            }
        }
        List pool(n);
        iota(pool.begin(),pool.end(),0);
        sort(pool.begin(),pool.end(),[&degree](int i,int j) {
            return degree[i]<degree[j];
        });
        visit(pool,t+1);
        cout<<t+1<<" "<<a<<" "<<b<<" "<<c<<" "<<n<<" "
            <<points<<" "<<steps<<endl;
    }
};

// Fail before the proof run if either type of contradiction is missed
// or a realizable example is incorrectly excluded.
void controls() {
    Search test;
    test.t=4;
    test.chosen={0,1};
    test.vertices={{0,1,2},{0,1,3}};
    test.check();
    if (test.points!=1 || test.steps!=0) throw runtime_error("point control");
    test.vertices={{0,1,2},{1,2,3}};
    test.check();
    if (test.points!=1 || test.steps!=1) throw runtime_error("step control");
    test.t=9;
    test.vertices={{0,3,5,7},{1,4,7},{2,6,8}};
    test.chosen={0,1,2};
    for (const auto& p: test.vertices) for (const auto& q: test.vertices)
        if (p!=q && !smaller(p,q) && !smaller(q,p))
            throw runtime_error("valid example rejected by graph");
    try {
        test.check();
    } catch (const runtime_error& e) {
        if (string(e.what())=="unresolved family") return;
        throw;
    }
    throw runtime_error("valid example rejected by elimination");
}

int main() {
    controls();
    cout<<"k a b c fragments forced_points forced_steps"<<endl;
    for (int t=9; t<=13; ++t) for (int a=1; a<t; ++a)
        for (int c=a; c<t-a; ++c) {
            int b=t-a-c;
            if (min(a,c)*b >= t+1) Search().run(a,b,c);
        }
    cout<<"PASS"<<endl;
}
