# 0.33: weapon models from weapons.dat (Quaternius / Kenney, CC0) drawn as extra instanced meshes.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('constexpr int meshes=11;','''constexpr int meshes=112;
// Weapon models: each colour part of each weapon is one mesh (index >= 11).
struct WeaponPart{int k;V color;};vector<WeaponPart> weaponParts[6];bool weaponModels=false;
const float weaponLen[6]={.34f,1.f,1.f,1.05f,.86f,.86f},weaponGrip[6]={.2f,.3f,.24f,.3f,.3f,.3f},weaponLift[6]={.06f,.08f,.02f,.06f,.06f,.06f};''')
r(''' }else if(k>=6){
 // Hand-shaped profiles.''',''' }else if(k>=11){
 // Weapon parts are appended after the loop.
 }else if(k>=6){
 // Hand-shaped profiles.''')
r(''' num[k]=verts.size()/2-first[k];
 }
 GLuint vb;GenBuffers(1,&vb);''',''' num[k]=verts.size()/2-first[k];
 if(k==10){// Weapon models.
 wchar_t path[2048];GetModuleFileNameW(nullptr,path,2048);wstring base(path);base.resize(base.find_last_of(wchar_t(92))+1);
 FILE* w=_wfopen((base+L"weapons.dat").c_str(),L"rb");int next=11;
 if(w){int count=0;bool ok=fread(&count,4,1,w)==1&&count==6;
 for(int g=0;g<6&&ok;g++){int parts=0;ok=fread(&parts,4,1,w)==1;
 for(int p=0;p<parts&&ok;p++){float c[3];int nt=0;ok=fread(c,4,3,w)==3&&fread(&nt,4,1,w)==1&&nt>0&&nt<100000;if(!ok)break;
 vector<float> t(size_t(nt)*18);ok=fread(t.data(),4,t.size(),w)==t.size();if(!ok||next>=meshes)break;
 first[next]=verts.size()/2;for(size_t i=0;i<t.size();i+=6){verts.push_back({t[i],t[i+1],t[i+2]});verts.push_back({t[i+3],t[i+4],t[i+5]});}
 num[next]=verts.size()/2-first[next];weaponParts[g].push_back({next,{c[0],c[1],c[2]}});next++;}}
 fclose(w);weaponModels=ok;}
 for(;next<meshes;next++){first[next]=verts.size()/2;num[next]=0;}
 break;}
 }
 GLuint vb;GenBuffers(1,&vb);''')
r(''' for(int k:{0,1,2,3,6,7,8,9,10,4,5}){''',''' static vector<int> order;if(order.empty()){order={0,1,2,3,6,7,8,9,10};for(int k=11;k<meshes;k++)if(num[k])order.push_back(k);order.push_back(4);order.push_back(5);}
 for(int k:order){''')
# Hero: draw the model instead of the box gun.
r(''' add(1,hand+gu*len*.38f,gu*len*.48f,v*wide,gz*wide,ink,0);
 add(1,hand+gu*len*.43f+gz*wide,gu*len*.41f,v*wide*.8f,gz*.028f,kit.color,1);
 if(gun==2||gun==4){for(float side:{-1.f,1.f})rod(hand+v*.09f*side,hand+v*.09f*side+gu*len,.055f,kit.color,gun==4?1:2);}
 if(gun==3||gun==5)rod(hand+gu*len*.68f,hand+gu*len,wide*1.23f,kit.color,2,3);
 if(gun==4)spot(hand+gu*len,.53,kit.color,.86f);''',''' if(weaponModels&&!weaponParts[gun].empty()){
 float L=weaponLen[gun];V o=hand-gu*(L*weaponGrip[gun])+gz*(L*weaponLift[gun]);V gv=cross(gz,gu);
 for(auto& wp:weaponParts[gun])group[wp.k].push_back({o,gu*L,gv*L,gz*L,wp.color,0});
 len=L*(1-weaponGrip[gun]);hand+=gz*(L*weaponLift[gun]);
 if(gun==4)spot(hand+gu*len,.4f,kit.color,.6f);
 }else{
 add(1,hand+gu*len*.38f,gu*len*.48f,v*wide,gz*wide,ink,0);
 add(1,hand+gu*len*.43f+gz*wide,gu*len*.41f,v*wide*.8f,gz*.028f,kit.color,1);
 if(gun==2||gun==4){for(float side:{-1.f,1.f})rod(hand+v*.09f*side,hand+v*.09f*side+gu*len,.055f,kit.color,gun==4?1:2);}
 if(gun==3||gun==5)rod(hand+gu*len*.68f,hand+gu*len,wide*1.23f,kit.color,2,3);
 if(gun==4)spot(hand+gu*len,.53,kit.color,.86f);}''')
f.write_text(s,'utf8');print('ok')
