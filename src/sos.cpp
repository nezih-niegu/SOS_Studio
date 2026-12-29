// SOS 0.1 | C++17 interpreter for a restricted SAS grammar.
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <regex>
#include <sstream>
#include <vector>
using namespace std;
using Fields=vector<string>;
using Row=map<string,string>;
void check(bool ok,string message){if(!ok)throw runtime_error(message);}
Fields words(string text){
    istringstream in(text); Fields out;
    for(string s;in>>s;)out.push_back(s);
    return out;
}
Fields csv(string line){
    if(!line.empty() && line.back()=='\r')line.pop_back();
    Fields row(1); bool quoted=false;
    for(size_t i=0;i<line.size();++i){
        char c=line[i];
        if(c=='"'){
            if(quoted && i+1<line.size() && line[i+1]=='"'){row.back()+='"';++i;}
            else quoted=!quoted;
        }else if(c==',' && !quoted)row.emplace_back();
        else row.back()+=c;
    }
    check(!quoted,"Multiline or incomplete CSV field");
    return row;
}
double number(string s){
    size_t used=0;double x=stod(s,&used);
    check(used==s.size() && isfinite(x),"Invalid numeric value: "+s);
    return x;
}
int main(int argc,char** argv)try{
    check(argc==2,"Usage: sos SOS.sas");
    ifstream script(argv[1]);check(bool(script),"Cannot open script");
    string program((istreambuf_iterator<char>(script)),{});
    program=regex_replace(program,regex(R"(/\*[\s\S]*?\*/)")," ");
    program=regex_replace(program,regex(R"(\s+)")," ");
    istringstream in(program);
    auto expect=[&](string pattern){
        string s;check(bool(getline(in,s,';')) && !in.eof(),"Expected "+pattern+" with semicolon");
        smatch m;check(regex_match(s,m,regex(" *"+pattern+" *",regex::icase)),"Unsupported statement: "+s);
        return Fields(m.begin(),m.end());
    };
    string table=expect("data ([a-z_][a-z_0-9]*)")[1];
    string path=expect("infile '([^']+)' dsd dlm=',' firstobs=2 lrecl=1048576 truncover")[1];
    auto tokens=words(expect("input (.+)")[1]);expect("run");
    Fields cols;map<string,int> widths;
    for(auto s:tokens){
        if(regex_match(s,regex(R"(:\$[0-9]+\.)"))){
            check(!cols.empty(),"Missing character column");widths[cols.back()]=stoi(s.substr(2));
        }else{check(!widths.count(s),"Duplicate field");cols.push_back(s);widths[s]=0;}
    }
    ifstream file(path);string line;check(bool(getline(file,line)),"Cannot read "+path);
    check(csv(line)==cols,"CSV header differs from INPUT");
    vector<Row> rows;
    while(getline(file,line)){
        auto fields=csv(line);check(fields.size()==cols.size(),"Wrong field count at record "+to_string(rows.size()+1));
        Row row;
        for(size_t i=0;i<cols.size();++i){
            auto k=cols[i],v=fields[i];
            if(widths[k])check(int(v.size())<=widths[k],"Field too long: "+k);
            else if(v==".")v="";else if(!v.empty())number(v);
            row[k]=v;
        }
        rows.push_back(row);
    }
    check(!rows.empty(),"No input records");
    cout<<setprecision(12)<<"procedure,group,variable,level,n,nmiss,mean,std,min,max,percent\n";
    while(in>>ws && in.peek()!=EOF){
        auto proc=expect("proc (means|freq) data="+table+"( n nmiss mean std min max)?");
        if(regex_match(proc[1],regex("freq",regex::icase))){
            check(proc[2].empty(),"Bad FREQ options");
            for(auto k:words(expect("tables (.+) / missing")[1])){
                check(widths.count(k),"Unknown column "+k);
                map<string,int> counts;
                for(auto& r:rows)++counts[r.at(k)];
                for(auto& [v,n]:counts){
                    check(v.find_first_of(",\"")==string::npos,"Only plain frequency levels supported");
                    cout<<"freq,ALL,"<<k<<","<<v<<","<<n<<",,,,,,"<<100.0*n/rows.size()<<"\n";
                }
            }
        }else{
            check(!proc[2].empty(),"Expected n nmiss mean std min max");
            auto step=expect("(class|var) (.+)");
            string key;
            if(regex_match(step[1],regex("class",regex::icase))){
                key=step[2];check(widths.count(key),"Unknown class");step=expect("(var) (.+)");
            }
            map<string,vector<const Row*>> groups;
            for(auto& r:rows){
                string g=key.empty()?"ALL":r.at(key);
                check(g.find_first_of(",\"")==string::npos,"Only plain group labels supported");
                if(!g.empty())groups[g].push_back(&r);
            }
            for(auto& [g,group]:groups)for(auto k:words(step[2])){
                check(widths.count(k)&&!widths[k],"Expected numeric column "+k);
                int n=0;double mean=0,m2=0,lo=INFINITY,hi=-INFINITY;
                for(auto r:group)if(!r->at(k).empty()){
                    double x=number(r->at(k)),delta=x-mean;
                    mean+=delta/++n;m2+=delta*(x-mean);lo=min(lo,x);hi=max(hi,x);
                }
                cout<<"means,"<<g<<","<<k<<",,"<<n<<","<<group.size()-n<<",";
                if(n)cout<<mean;
                cout<<",";
                if(n>1)cout<<sqrt(m2/(n-1));
                cout<<",";
                if(n)cout<<lo;
                cout<<",";
                if(n)cout<<hi;
                cout<<",\n";
            }
        }
        expect("run");
    }
}catch(const exception& e){cerr<<"SOS: "<<e.what()<<"\n";return 1;}
