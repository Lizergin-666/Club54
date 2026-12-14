# 0.37 Gear: grenades, cluster, heavy bomb, napalm, glass wall, bridge, roller; new explosion FX, shake, sounds.
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'source'/'club.cpp';s=p.read_text('utf8')
def r(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:80],s.count(a));s=s.replace(a,b)

# ---------- data (before clearFX, so reset clears it) ----------
r("void clearFX(){booms.clear();drops.clear();stains.clear();novas.clear();puffs.clear();shockwaves.clear();flash=0;}",
r"""// 0.37 gear FX: flipbook sprites (own procedural sheets), light flashes, debris.
struct Sprite3{V p,v;float age,life,size,grow,rot,spinRate,alpha;int sheet;float rise;};vector<Sprite3> fxs;
struct Glow{V p;float age,life,size;int color;float amp;};vector<Glow> glows;
struct Debris{V p,v;float ttl,size,angle,spin,len;int color;bool trail;};vector<Debris> debris;
GLuint gearTex[3]={};float shakeAmp=0;
void clearGear();
void clearFX(){booms.clear();drops.clear();stains.clear();novas.clear();puffs.clear();shockwaves.clear();flash=0;fxs.clear();glows.clear();debris.clear();shakeAmp=0;clearGear();}""")

# ---------- sound bank: 14 new slots ----------
r("Voice voices[24];vector<short> bank[34];","Voice voices[32];vector<short> bank[48];")
r("""L"step0",L"step1",L"step2",L"step3",L"growl0",L"growl1",L"growl2",L"growl3",L"growl4",L"growl5",L"growl6",L"growl7",L"growl8",L"growl9"};
 for(int i=0;i<34;i++)""","""L"step0",L"step1",L"step2",L"step3",L"growl0",L"growl1",L"growl2",L"growl3",L"growl4",L"growl5",L"growl6",L"growl7",L"growl8",L"growl9",
 L"gren",L"grendull",L"bomb",L"pop",L"ignite",L"flame",L"shield",L"shatter",L"clank",L"girder",L"collapse",L"swish",L"roll",L"thud"};
 for(int i=0;i<48;i++)""")

# ---------- the gear module, before step() ----------
GEAR=r"""
// ===== 0.37 Снаряжение: граната, кассета, фугас, напалм, стекло, мост, каток =====
enum {G_FRAG,G_CLUSTER,G_BOMB,G_NAPALM,G_GLASS,G_BRIDGE,G_ROLLER,GEARS,G_BOMBLET=100};
enum {S_GREN=34,S_DULL,S_BOMB,S_POP,S_IGNITE,S_FLAME,S_SHIELD,S_SHATTER,S_CLANK,S_GIRDER,S_COLLAPSE,S_SWISH,S_ROLL,S_THUD};
struct GearKit{const wchar_t *name,*hint;int color;float recharge;int charges;};
const GearKit gearKits[GEARS]={
 {L"Граната",L"глухой хлопок, 4,5 м",0x9fd35a,3.5f,3},
 {L"Кассета",L"раскрывается: 8 бомбочек",0xffc040,9.f,2},
 {L"Фугас",L"огромный взрыв, 9 м",0xff5a2a,16.f,1},
 {L"Напалм",L"огонь течёт вниз по горе",0xff8a1e,12.f,2},
 {L"Стекло",L"стена 8 м на 25 с",0x8fe9ff,20.f,1},
 {L"Мост",L"металл, от тебя до курсора",0xb8c4d6,5.f,2},
 {L"Каток",L"шипастый вал по толпе",0xd9dde6,14.f,1}};
int gearSel=0,gearLeft[GEARS];float gearT[GEARS];
struct Thrown{V p,v;int kind;float fuse,age,spin;bool landed;};vector<Thrown> thrown;
struct Fire{V p,v;float age,life,size;bool flow;};vector<Fire> fires;
struct Glass{V a,b;float h,age,life,hp;};vector<Glass> walls;
struct Span{V a,b;float hp,born;bool alive;};
struct Bridge{vector<Span> s;float age;};vector<Bridge> bridges;
struct Roller{V p,v,axis;float age,rot,hitCD,rollCD;};vector<Roller> rollers;
map<unsigned,float> burning;float girderCD=0,thudCD=0;
unsigned burnKey(const Guest& g){unsigned k;memcpy(&k,&g.seed,4);return k;}
void clearGear(){thrown.clear();fires.clear();walls.clear();bridges.clear();rollers.clear();burning.clear();
 for(int i=0;i<GEARS;i++){gearLeft[i]=gearKits[i].charges;gearT[i]=0;}fill(begin(dirty),end(dirty),true);rebuild=true;}
void shake(V p,float power){float d=(p-hero).len();shakeAmp=min(1.3f,shakeAmp+power/(1+d*.1f));}
V shakeOffset(){float a=shakeAmp*shakeAmp*.32f;return V{sinf(clockT*83)*a,cosf(clockT*67)*a,sinf(clockT*59)*a*.5f};}
void soundAt(V p,int k,float base=1){float d=(p-hero).len();cue(k,clamp(base*(1.15f-d/48.f),.22f,1.f));}
void addSprite(V p,V v,float delay,float life,float size,float grow,int sheet,float alpha=1,float rise=0){
 if(fxs.size()>=900)return;fxs.push_back({p,v,-delay,life,size,grow,noiseFX()*6.28f,(noiseFX()-.5f)*1.1f,alpha,sheet,rise});}
void dirtyLine(V a,V b){V d=b-a;int n=int(V{d.x,d.y}.len()/.4f)+1;for(int i=0;i<=n;i++){V q=a+d*(float(i)/n);invalidate(cell(q));}}
void shatter(Glass& g){V d=g.b-g.a;soundAt((g.a+g.b)*.5f,S_SHATTER);
 for(int i=0;i<44&&debris.size()<420;i++){V q=g.a+d*noiseFX()+Z*(pathHeight(g.a+d*.5f)+noiseFX()*g.h);
 debris.push_back({q,dir(noiseFX()*6.28f)*(1+3*noiseFX())+Z*(1+3*noiseFX()),1.3f+noiseFX(),.05f+.07f*noiseFX(),noiseFX()*6,(noiseFX()-.5f)*25,0,noiseFX()<.5f?0xbff6ff:0x6fd8ee,false});}
 g.life=-1;}
void breakSpan(Span& sp){
 if(!sp.alive)return;sp.alive=false;dirtyLine(sp.a,sp.b);
 V d=sp.b-sp.a,side=cross(Z,d).unit();
 for(int k=-1;k<=1;k++)if(debris.size()<420)debris.push_back({(sp.a+sp.b)*.5f+side*(.75f*k),V{noiseFX()-.5f,noiseFX()-.5f,0}*2.f+Z*(1.5f+noiseFX()),2.4f,.09f,atan2f(d.y,d.x),(noiseFX()-.5f)*4,V{d.x,d.y}.len()*.5f,0x8d97a8,false});
 burst((sp.a+sp.b)*.5f,0xffd27a,16);
 if(girderCD<=0){soundAt(sp.a,S_COLLAPSE,.9f);girderCD=.35f;}}
void damageStructs(V p,float radius,int power){
 for(auto& g:walls){V d=g.b-g.a;float t=clamp(dot3(p-g.a,d)/max(.01f,dot3(d,d)),0.f,1.f);V q=g.a+d*t;q.z=p.z;
 if((q-p).len()<radius*.8f){g.hp-=power==2?99.f:power==1?5.f:1.5f;if(g.hp<=0)shatter(g);}}
 for(auto& b:bridges)for(auto& sp:b.s)if(sp.alive){V m=(sp.a+sp.b)*.5f;if((m-p).len()<radius*.75f){sp.hp-=power==2?99.f:power==1?7.f:2.5f;if(sp.hp<=0)breakSpan(sp);}}}
// Explosion: flash, staggered fireball lobes, rising smoke (a mushroom for the heavy bomb), dust ring, debris with trails.
void detonate(V p,float radius,int power){
 float s=radius;
 if(glows.size()<60)glows.push_back({p+Z*.7f,0,power==2?.42f:.2f,s*(power==2?2.4f:1.7f),0xfff1cf,1.f});
 if(novas.size()<16)novas.push_back({p,0,s*1.2f,0xff9a3c});
 int lobes=power==2?16:power==1?7:3;
 for(int i=0;i<lobes;i++){V o=V{noiseFX()-.5f,noiseFX()-.5f,noiseFX()*.7f}*(s*.5f);
 addSprite(p+o+Z*(.25f+.25f*s*noiseFX()),o*1.1f+Z*(.7f+.8f*noiseFX()),i*.03f*noiseFX(),.75f+.45f*noiseFX()+.3f*power,s*(.45f+.25f*noiseFX()),s*(.85f+.35f*noiseFX()),0);}
 int cloud=power==2?24:power==1?10:3;
 for(int i=0;i<cloud;i++){float h=noiseFX();V o=V{noiseFX()-.5f,noiseFX()-.5f,0}*(s*.55f);
 float up=power==2?2.f+5.f*h:.7f+1.3f*h;
 addSprite(p+o+Z*(.4f+h*s*.25f),o*.35f+Z*up,.18f+.45f*noiseFX(),(power==2?7.f:3.4f)+2*noiseFX(),s*(.45f+.3f*noiseFX()),s*(1.3f+.7f*noiseFX())*(power==2?1.25f:1.f),1,power==2?.9f:.75f,power==2?-.32f:0);}
 if(power==2)for(int i=0;i<12;i++){V d=dir(i*.5236f+noiseFX()*.3f);
 addSprite(p+Z*9.f+d*1.8f,d*1.7f+Z*.5f,1.f+.3f*noiseFX(),7.f,3.f,7.5f,1,.85f);
 addSprite(p+Z*(3.f+5.f*noiseFX()),Z*1.2f,.6f+.5f*noiseFX(),6.f,2.f,4.f,1,.8f);}
 int ring=power==2?22:power?11:4;
 for(int i=0;i<ring&&puffs.size()<220;i++){V u=dir(i*6.283f/ring+noiseFX()*.3f);
 puffs.push_back({p+u*.4f+Z*.15f,u*(power==2?12.f:6.5f)*(.8f+.4f*noiseFX()),0,1.1f+power*.5f,.4f,s*.42f,.38f,0x8a7e74});}
 int nd=power==2?44:power?18:5;
 for(int i=0;i<nd&&debris.size()<420;i++){float a=noiseFX()*6.28f,up=.4f+noiseFX();
 debris.push_back({p+Z*.25f,dir(a)*(2.5f+6.5f*noiseFX())*(power==2?1.7f:1.f)+Z*(4.5f+7*up)*(power==2?1.45f:1.f),1.4f+noiseFX(),(.05f+.09f*noiseFX())*(power==2?1.6f:1.f),a,(noiseFX()-.5f)*20,0,noiseFX()<.5f?0x2a2220:0x4a3b33,power>0&&noiseFX()<.45f});}
 burst(p+Z*.3f,0xffb050,fx?(power==2?80:power?36:12):10);
 if(power&&shockwaves.size()<3)shockwaves.push_back({p+Z*.3f,0,power==2?.9f:.55f,s*(power==2?1.6f:1.3f)});
 if(stains.size()<600)stains.push_back({V{p.x,p.y,0.f},0,s*.42f,rnd(0,6.28f),0x140f0f});
 shake(p,power==2?1.1f:power?.42f:.12f);
 float d=(p-hero).len();
 // Frag grenades thud (dull) unless close; the heavy bomb is the full blast; bomblets pop.
 if(power==2)soundAt(p,S_BOMB);else if(power==1)soundAt(p,d<8?S_GREN:S_DULL);else soundAt(p,S_POP,.75f);
 for(int j=int(guests.size())-1;j>=0;--j){
 V q=guests[j].p-p;q.z=0;float dist=q.len();if(dist>=radius)continue;
 float dz=standing(guests[j])+1-p.z;dist=sqrtf(dist*dist+dz*dz*.5f);if(dist>radius)continue;
 V axis=q.len()>.3f?q.unit():dir(noiseFX()*6.28f);float f=1-dist/radius;
 hitGuest(j,3,axis*(power==2?7.f+11*f:4.5f+6*f)+Z*(power==2?3.f:1.f),power==0&&f<.35f?2:9);}
 damageStructs(p,radius,power);
}
V useTarget(){
 if(fpsView){V o=eyePos,d=eyeDir;for(float t=1;t<45;t+=.2f){V q=o+d*t;float h=pathHeight(q);if(q.z<=h){q.z=h;return q;}}
 V q=o+d*45;q.z=pathHeight(q);return q;}
 float sx=(mouseX*2-1)*cw,sy=(mouseY*2-1)*ch;
 for(float z=18;z>0;z-=.06f){V q=planePoint(sx,sy,z);if(pathHeight(q)>=z){q.z=z;return q;}}
 V q=planePoint(sx,sy,0);q.z=0;return q;}
void placeGlass(V t){
 V d=t-hero;d.z=0;V n=d.len()>.1f?d.unit():dir(aim),along=cross(Z,n);
 if(walls.size()>=3)shatter(walls.front());
 walls.erase(remove_if(walls.begin(),walls.end(),[](const Glass& g){return g.life<0;}),walls.end());
 Glass g{t-along*4.f,t+along*4.f,2.9f,0,25.f,12.f};g.a.z=g.b.z=0;walls.push_back(g);soundAt(t,S_SHIELD,.9f);
 for(int i=0;i<10&&puffs.size()<220;i++)puffs.push_back({g.a+(g.b-g.a)*(i/9.f)+Z*(pathHeight(t)+.1f),n*(noiseFX()-.5f)*2,0,.8f,.3f,1.1f,.3f,0x9fe8ff});}
bool buildBridge(V from,V to){
 V d=to-from;float len=V{d.x,d.y}.len();if(len<2.f)return false;
 if(len>30.f){to=from+V{d.x,d.y,0}*(30.f/len);to.z=pathHeight(to);len=30.f;}
 if(bridges.size()>=4){for(auto& sp:bridges.front().s)breakSpan(sp);bridges.erase(bridges.begin());}
 Bridge b;b.age=0;int n=max(2,int(ceilf(len/1.6f)));
 for(int i=0;i<n;i++){V a=from+(to-from)*(float(i)/n),c=from+(to-from)*(float(i+1)/n);b.s.push_back({a,c,8.f,.07f*i,true});}
 bridges.push_back(b);return true;}
void launchRoller(){
 if(rollers.size()>=3)rollers.erase(rollers.begin());
 V f=dir(aim);Roller r{hero+f*2.4f+Z*(foot+.9f),f*8.f,cross(Z,f),0,0,0,0};rollers.push_back(r);soundAt(hero,S_THUD,.8f);}
bool useGearAt(V t){
 if(!runMode())return false;int g=gearSel;if(gearLeft[g]<=0)return false;bound(t);
 V a=hero+Z*(foot+1.6f)+dir(aim)*.4f;
 if(g<=G_NAPALM){
 float dist=V{t.x-a.x,t.y-a.y}.len(),T=clamp(.5f+dist/14.f,.6f,1.6f);
 V v=(t-a)*(1/T);v.z+=9.f*T;
 thrown.push_back({a,v,g,g==G_FRAG?1.9f:g==G_CLUSTER?T*.7f:9.f,0,noiseFX()*6,false});cue(S_SWISH,.55f);}
 else if(g==G_GLASS)placeGlass(t);
 else if(g==G_BRIDGE){if(!buildBridge(hero+Z*foot,t))return false;}
 else launchRoller();
 gearLeft[g]--;return true;}
void useGear(){if(!pauseGame&&!choosing)useGearAt(useTarget());}
void spillNapalm(V p,V v){
 soundAt(p,S_IGNITE);soundAt(p,S_FLAME,.7f);shake(p,.18f);
 if(glows.size()<60)glows.push_back({p+Z*.5f,0,.35f,4.f,0xffa040,.9f});
 for(int i=0;i<5;i++)addSprite(p+V{noiseFX()-.5f,noiseFX()-.5f,0}*1.5f+Z*.4f,Z*1.5f,i*.05f,.9f,1.f,2.6f,0,.9f);
 V flat{v.x,v.y,0};
 for(int i=0;i<48&&fires.size()<320;i++){float a=noiseFX()*6.28f;
 fires.push_back({p+dir(a)*(.3f*noiseFX()),dir(a)*(1.f+3.5f*noiseFX())+flat*.3f,0,6.5f+4*noiseFX(),.75f+.5f*noiseFX(),true});}}
void gearTick(float dt){
 if(!runMode())return;
 shakeAmp=max(0.f,shakeAmp-dt*2.2f);girderCD-=dt;thudCD-=dt;
 for(int g=0;g<GEARS;g++)if(gearLeft[g]<gearKits[g].charges){if((gearT[g]+=dt)>=gearKits[g].recharge){gearT[g]=0;gearLeft[g]++;}}else gearT[g]=0;
 // Thrown items: arc, bounce off glass and the heap, roll downhill.
 for(int i=int(thrown.size())-1;i>=0;--i){auto& t=thrown[i];t.age+=dt;t.spin+=dt*13;
 t.v.z-=18*dt;V np=t.p+t.v*dt;
 for(auto& w:walls){V d=w.b-w.a;V n=cross(Z,d).unit();float s0=dot3(t.p-w.a,n),s1=dot3(np-w.a,n);
 if((s0>0)==(s1>0))continue;float along=dot3(np-w.a,d)/dot3(d,d);float top=pathHeight(w.a+d*clamp(along,0.f,1.f))+w.h;
 if(along<0||along>1||np.z>top)continue;
 t.v=t.v-n*(2*dot3(t.v,n));t.v=t.v*.45f;np=t.p;cue(S_CLANK,.25f);break;}
 float h=pathHeight(np);bool boom=t.age>9;
 if(np.z<h){np.z=h;
 if(t.kind==G_FRAG){if(!t.landed&&thudCD<=0){soundAt(np,S_CLANK,.3f);thudCD=.1f;}t.landed=true;
 t.v.z=fabsf(t.v.z)*.28f;t.v.x*=.55f;t.v.y*=.55f;}
 else boom=true;}
 if(t.landed){V g{pathHeight(np+X*.3f)-pathHeight(np-X*.3f),pathHeight(np+Y*.3f)-pathHeight(np-Y*.3f),0};t.v+=g*(-14.f*dt);t.v.x*=expf(-dt*1.5f);t.v.y*=expf(-dt*1.5f);}
 t.p=np;bound(t.p);
 if(t.kind==G_FRAG&&t.age>=t.fuse)boom=true;
 if(t.kind==G_CLUSTER&&t.age>=t.fuse){
 // Opens in the air: eight bomblets fan out and pop where they land.
 V base=t.v*.35f;Thrown c=t;
 for(int k=0;k<8;k++){Thrown b{c.p,base+dir(k*.785f+noiseFX()*.4f)*(3.5f+2.5f*noiseFX())+Z*(1.5f+noiseFX()),G_BOMBLET,9,0,noiseFX()*6,false};thrown.push_back(b);}
 burst(c.p,0xffc040,14);soundAt(c.p,S_POP,.45f);thrown[i]=thrown.back();thrown.pop_back();continue;}
 if(boom){Thrown c=t;thrown[i]=thrown.back();thrown.pop_back();
 if(c.kind==G_FRAG)detonate(c.p,4.5f,1);else if(c.kind==G_BOMB)detonate(c.p,9.f,2);
 else if(c.kind==G_BOMBLET)detonate(c.p,2.7f,0);else if(c.kind==G_NAPALM)spillNapalm(c.p,c.v);}}
 // Napalm: blobs flow down the slope, burn and set guests on fire.
 static float heat[72*54];fill(begin(heat),end(heat),0.f);
 for(int i=int(fires.size())-1;i>=0;--i){auto& f=fires[i];f.age+=dt;
 if(f.age>=f.life){fires[i]=fires.back();fires.pop_back();continue;}
 if(f.flow){V g{pathHeight(f.p+X*.35f)-pathHeight(f.p-X*.35f),pathHeight(f.p+Y*.35f)-pathHeight(f.p-Y*.35f),0};
 f.v+=g*(-20.f*dt);f.v=f.v*expf(-dt*(1.2f+.3f*f.age));f.p+=f.v*dt;bound(f.p);
 if(f.v.len()<.2f&&f.age>2.5f)f.flow=false;}
 f.p.z=pathHeight(f.p)+.03f;
 int c=clamp(int(f.p.x+36),0,71)+72*clamp(int(f.p.y+27),0,53);heat[c]=max(heat[c],f.size*sat((f.life-f.age)/1.5f));
 if(fx&&noiseFX()<dt*.35f)addSprite(f.p+Z*.9f,Z*1.3f,0,2.4f,.5f,2.2f,1,.45f);}
 if(!fires.empty())for(auto& e:guests){int c=clamp(int(e.p.x+36),0,71)+72*clamp(int(e.p.y+27),0,53);
 if(heat[c]>.35f&&fabsf(standing(e)-pathHeight(e.p))<1.2f){unsigned k=burnKey(e);if(!burning.count(k))burning[k]=1.6f+.9f*noiseFX();}}
 // Burning guests panic, drip fire that spreads to neighbours, then drop.
 if(!burning.empty()){
 for(auto& b:burning)b.second-=dt;
 for(int j=int(guests.size())-1;j>=0;--j){auto it=burning.find(burnKey(guests[j]));if(it==burning.end())continue;auto& e=guests[j];
 e.p+=dir(e.seed*7+clockT*3.1f)*(2.2f*dt);
 if(noiseFX()<dt*2.f&&fires.size()<320)fires.push_back({e.p,{},0,1.4f,.55f,false});
 if(it->second<=0){V push=dir(e.angle)*2.f;burning.erase(it);hitGuest(j,0,push,99);}}
 for(auto it=burning.begin();it!=burning.end();)if(it->second<-3.f)it=burning.erase(it);else ++it;}
 // Glass walls hold the crowd back (stacked climbers can top them).
 for(int i=int(walls.size())-1;i>=0;--i){auto& w=walls[i];w.age+=dt;if(w.age>=w.life&&w.life>0)shatter(w);
 if(w.life<0){walls.erase(walls.begin()+i);continue;}
 V d=w.b-w.a;float L2=dot3(d,d);V n=cross(Z,d).unit();
 auto hold=[&](V& p,float z){float along=dot3(p-w.a,d)/L2;if(along<-.04f||along>1.04f)return;
 float top=pathHeight(w.a+d*clamp(along,0.f,1.f))+w.h;if(z>top-.35f)return;
 float sd=dot3(p-w.a,n);if(fabsf(sd)<.45f){float side=sd<0?-1.f:1.f;p+=n*(side*.45f-sd);}};
 for(auto& e:guests){V q=e.p;hold(q,standing(e));e.p.x=q.x;e.p.y=q.y;}
 V hq=hero;hold(hq,foot);hero.x=hq.x;hero.y=hq.y;}
 // Bridges: spans appear one by one, bullets and blasts break them.
 for(int bi=int(bridges.size())-1;bi>=0;--bi){auto& b=bridges[bi];float prev=b.age;b.age+=dt;bool any=false;
 for(auto& sp:b.s){if(sp.alive)any=true;if(prev<sp.born&&b.age>=sp.born){dirtyLine(sp.a,sp.b);if(int(sp.born/.07f+.5f)%2==0)soundAt(sp.a,S_CLANK,.5f);}}
 if(!any){bridges.erase(bridges.begin()+bi);continue;}}
 if(!bridges.empty())for(auto& sh:shots){if(explosive(sh.id)||sh.ttl<=0)continue;V a=sh.p-sh.v*dt,bb=sh.p;
 for(auto& b:bridges)for(auto& sp:b.s){if(!sp.alive||b.age<sp.born)continue;
 V m=(sp.a+sp.b)*.5f;if((m-bb).len()>3.f&&(m-a).len()>3.f)continue;
 for(int k=0;k<=4;k++){V q=a+(bb-a)*(k*.25f);V d=sp.b-sp.a;float t=clamp(dot3(q-sp.a,d)/dot3(d,d),0.f,1.f);V c=sp.a+d*t;
 if(V{q.x-c.x,q.y-c.y}.len()<.8f&&q.z>c.z-.7f&&q.z<c.z+.3f){sp.hp-=sh.id==4?2.f:sh.id==2?.6f:1.f;sh.ttl=0;burst(q,0xffe0a0,5);
 if(girderCD<=0){soundAt(q,S_GIRDER,.6f);girderCD=.12f;}if(sp.hp<=0)breakSpan(sp);break;}}
 if(sh.ttl<=0)break;}}
 // Roller: rolls downhill and along its push, crushing everything in its width.
 for(int i=int(rollers.size())-1;i>=0;--i){auto& r=rollers[i];r.age+=dt;r.hitCD-=dt;r.rollCD-=dt;
 V g{pathHeight(r.p+X*.5f)-pathHeight(r.p-X*.5f),pathHeight(r.p+Y*.5f)-pathHeight(r.p-Y*.5f),0};
 r.v+=g*(-14.f*dt);float sp=V{r.v.x,r.v.y}.len();
 if(sp<5.f&&sp>.01f)r.v=r.v*(5.f/sp);if(sp>15.f)r.v=r.v*(15.f/sp);sp=V{r.v.x,r.v.y}.len();
 r.p.x+=r.v.x*dt;r.p.y+=r.v.y*dt;float h=pathHeight(r.p)+.9f;r.p.z+=(h-r.p.z)*min(1.f,dt*10);
 V f=V{r.v.x,r.v.y,0}.unit();r.axis=cross(Z,f);r.rot+=sp*dt/.9f;
 if(r.rollCD<=0){soundAt(r.p,S_ROLL,.7f);r.rollCD=2.6f;}
 if(fx&&noiseFX()<dt*12&&puffs.size()<220)puffs.push_back({r.p-f*.6f-Z*.8f,f*-1.f+Z*.5f,0,.7f,.3f,1.f,.3f,0x8a7e74});
 for(int j=int(guests.size())-1;j>=0;--j){auto& e=guests[j];V q=e.p-r.p;q.z=0;
 if(fabsf(dot3(q,r.axis))<1.75f&&fabsf(dot3(q,f))<1.15f&&fabsf(standing(e)+.9f-r.p.z)<1.9f){
 hitGuest(j,2,f*(9.f+sp)+Z*3.f,99);if(r.hitCD<=0){soundAt(r.p,S_THUD,.7f);r.hitCD=.18f;}}}
 for(auto& w:walls){V d=w.b-w.a;float along=dot3(r.p-w.a,d)/dot3(d,d);if(along>-.1f&&along<1.1f&&fabsf(dot3(r.p-w.a,cross(Z,d).unit()))<1.f)shatter(w);}
 if(r.age>9||fabsf(r.p.x)>35||fabsf(r.p.y)>26){for(int k=0;k<8&&puffs.size()<220;k++)puffs.push_back({r.p-Z*.5f,dir(k*.8f)*4,0,1.f,.4f,1.6f,.4f,0x8a7e74});
 soundAt(r.p,S_THUD);rollers.erase(rollers.begin()+i);}}
 // FX lifetimes.
 for(int i=int(fxs.size())-1;i>=0;--i){auto& q=fxs[i];q.age+=dt;if(q.age<0)continue;q.p+=q.v*dt;q.v=q.v*expf(-dt*1.6f);q.v.z+=q.rise*dt;
 if(q.age>=q.life){fxs[i]=fxs.back();fxs.pop_back();}}
 for(int i=int(glows.size())-1;i>=0;--i)if((glows[i].age+=dt)>=glows[i].life){glows[i]=glows.back();glows.pop_back();}
 for(int i=int(debris.size())-1;i>=0;--i){auto& d=debris[i];d.ttl-=dt;d.v.z-=18*dt;d.p+=d.v*dt;d.angle+=d.spin*dt;
 float h=pathHeight(d.p);if(d.p.z<h){d.p.z=h;d.v=d.v*.3f;d.v.z=fabsf(d.v.z);d.spin*=.4f;d.trail=false;}
 if(d.trail&&fx&&noiseFX()<dt*30)addSprite(d.p,Z*.3f,0,.9f,.18f,.7f,1,.5f);
 if(d.ttl<=0){debris[i]=debris.back();debris.pop_back();}}
}
void drawGear(){
 if(!runMode())return;
 for(auto& t:thrown){V a=dir(t.spin),b=cross(Z,a);float k=t.kind==G_BOMB?2.4f:t.kind==G_NAPALM?1.6f:t.kind==G_CLUSTER?1.3f:t.kind==G_BOMBLET?.6f:1.f;
 int col=t.kind==G_BOMBLET?0xffc040:gearKits[t.kind].color;
 add(2,t.p,a*(.1f*k),b*(.1f*k),(Z*cosf(t.spin*.7f)+a*sinf(t.spin*.7f))*(.13f*k),t.kind==G_FRAG?0x3c5a2a:col,2);
 if(t.kind==G_FRAG&&fmodf(t.age,.3f)<.12f)spot(t.p,.5f,0xff3030,1.2f);
 if(t.kind==G_NAPALM)spot(t.p,.8f,0xff8a1e,.9f);}
 int lit=0;for(auto& f:fires)if((lit++&1)==0&&lit<180&&visible(f.p))spot(f.p,1.1f+1.2f*f.size,0xff7420,.55f*sat((f.life-f.age)/1.5f)*sat(f.age*4));
 for(auto& w:walls){V d=w.b-w.a,n=cross(Z,d).unit();float rise=sat(w.age*3),fade=sat((w.life-w.age)*2);
 for(int k=0;k<8;k++){V c=w.a+d*((k+.5f)/8);float base=pathHeight(c)-.15f,hh=w.h*rise;
 add(4,c+Z*(base+hh*.5f),d*(.5f/8*1.02f),Z*(hh*.5f),n*.05f,w.hp<4&&fmodf(clockT,.2f)<.1f?0xffffff:0x8fe9ff,60.f+.6f*fade);
 if(k<7)rod(w.a+d*((k+1)/8.f)+Z*base,w.a+d*((k+1)/8.f)+Z*(base+hh),.035f,0xbfefff,2);}
 for(float z:{0.f,1.f}){V a=w.a+Z*(pathHeight(w.a)-.15f+z*w.h*rise),b=w.b+Z*(pathHeight(w.b)-.15f+z*w.h*rise);rod(a,b,.05f,0x6fd8ee,2);}}
 for(auto& b:bridges)for(auto& sp:b.s){if(!sp.alive||b.age<sp.born)continue;
 float grow=sat((b.age-sp.born)*7);V d=(sp.b-sp.a)*grow,side=cross(Z,d).unit(),a=sp.a,c=sp.a+d;
 // Modular truss: deck plate, two rails, diagonals and cross ties.
 V m=(a+c)*.5f;add(1,m-Z*.06f,d*.5f,side*.78f,Z*.06f,0x343a46,0);for(int k=1;k<4;k++)rod(a+d*(k*.25f)-side*.76f+Z*.01f,a+d*(k*.25f)+side*.76f+Z*.01f,.025f,0x6f7889,2);
 for(int k=-1;k<=1;k+=2){V o=side*(.78f*k);
 rod(a+o,c+o,.05f,0x9aa4b6,2);rod(a+o+Z*1.05f,c+o+Z*1.05f,.045f,0xb8c4d6,2);
 rod(a+o,c+o+Z*1.05f,.03f,0x8d97a8,2);rod(a+o+Z*1.05f,a+o,.035f,0x8d97a8,2);
 rod(a+o-Z*.06f,m+o-Z*.55f,.035f,0x6f7889,2);rod(m+o-Z*.55f,c+o-Z*.06f,.035f,0x6f7889,2);}
 rod(a-side*.78f,a+side*.78f,.04f,0x8d97a8,2);
 if(sp.hp<4&&fmodf(clockT+sp.born,.5f)<.1f)spot(m,.9f,0xffb040,.6f);}
 for(auto& r:rollers){V f=V{r.v.x,r.v.y,0}.unit();
 add(2,r.p,r.axis*1.65f,f*.8f,Z*.8f,0x4a4f5c,2);
 for(int ring=0;ring<5;ring++)for(int k=0;k<8;k++){float a=r.rot+k*.785f+ring*.39f;V rad=f*cosf(a)+Z*sinf(a),q=r.p+r.axis*(-1.3f+ring*.65f);
 rod(q+rad*.72f,q+rad*1.2f,.045f,0xd9dde6,2);}
 for(int k=-1;k<=1;k+=2)add(2,r.p+r.axis*(1.62f*k),r.axis*.08f,f*.88f,Z*.88f,0xff5a2a,1);}
 for(auto& d:debris){if(!visible(d.p))continue;V a=dir(d.angle);
 if(d.len>0){V e=a*d.len+Z*(sinf(d.angle*2.3f)*d.len*.5f);rod(d.p-e,d.p+e,d.size,d.color,2);}
 else add(1,d.p,a*d.size,cross(Z,a)*(d.size*.7f),Z*(d.size*.6f),d.color,d.color==0xbff6ff||d.color==0x6fd8ee?2:0);}
}
void drawGearSprites(){
 // Premultiplied flipbooks: smoke under fire, fire, then flames.
 glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA);
 auto frame=[](float t,float& u,float& v){int fr=min(63,max(0,int(t*64)));u=(fr%8)*.125f;v=1-(fr/8+1)*.125f;};
 for(int sheet:{1,0}){if(!gearTex[sheet])continue;glBindTexture(GL_TEXTURE_2D,gearTex[sheet]);glBegin(GL_QUADS);
 for(auto& q:fxs)if(q.sheet==sheet&&q.age>=0){float t=q.age/q.life,u,v;frame(t,u,v);
 float a=q.alpha*(sheet==1?sat(q.age*4)*(1-t*t):1.f);
 float big=sheet==0?1.4f:1.25f;sprite(q.p,big*(q.size+(q.grow-q.size)*(1-(1-t)*(1-t))),q.rot+q.spinRate*q.age,u,v,.125f,.125f,a,a,a,a);}
 glEnd();}
 if(gearTex[2]&&(!fires.empty()||!burning.empty())){glBindTexture(GL_TEXTURE_2D,gearTex[2]);glBlendFunc(GL_ONE,GL_ONE);glBegin(GL_QUADS);
 int n=0;for(auto& f:fires){if(!visible(f.p))continue;float k=sat((f.life-f.age)/1.5f)*sat(f.age*5),sz=(.45f+.6f*f.size)*k;if(sz<.05f)continue;
 float u,v;frame(fmodf(f.age*.9f+f.size*3,1.f),u,v);sprite(f.p+Z*(sz*.42f),sz,0,u,v,.125f,.125f,.6f,.6f,.6f,.7f);if(++n>400)break;}
 for(auto& e:guests){if(burning.empty())break;if(!burning.count(burnKey(e)))continue;V b=e.p+Z*standing(e);
 for(int k=0;k<2;k++){float u,v;frame(fmodf(clockT*.8f+e.seed+k*.37f,1.f),u,v);sprite(b+Z*(.75f+.55f*k),1.5f-.4f*k,0,u,v,.125f,.125f,1,1,1,1);}}
 glEnd();}
 glBindTexture(GL_TEXTURE_2D,glowTex);glBlendFunc(GL_SRC_ALPHA,GL_ONE);glBegin(GL_QUADS);
 for(auto& g:glows){float t=g.age/g.life;auto c=rgb(g.color);sprite(g.p,g.size*(.7f+.6f*t),0,0,0,1,1,c.x,c.y,c.z,g.amp*(1-t)*(1-t));}
 glEnd();glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);
}
// Structures in the support map: bridge decks are walkable (and climbable by the crowd).
void stampStructures(){
 for(auto& b:bridges)for(auto& sp:b.s){if(!sp.alive||b.age<sp.born)continue;V d=sp.b-sp.a,side=cross(Z,d).unit()*.8f;
 V a0=sp.a-side,a1=sp.a+side,b0=sp.b-side,b1=sp.b+side;stamp(a0,b0,b1);stamp(a0,b1,a1);}}
"""
r("void step(float dt){profT=Clock::now();",GEAR+"void step(float dt){profT=Clock::now();")

# stamp() is defined after step: forward declare it for the module.
# stamp() and sprite() are defined later: forward declare them for the module.
r("void updateSurface();\nfloat pathHeight(V);","void updateSurface();\nfloat pathHeight(V);\nvoid stamp(V a,V b,V c);void stampStructures();\nvoid sprite(V p,float size,float spin,float u0,float v0,float du,float dv,float r,float g,float b,float a);")
r(" for(int k=0;k<4;k++)group[k].resize(prior[k]);\n }\n"," for(int k=0;k<4;k++)group[k].resize(prior[k]);\n }\n stampStructures();\n")

# tick: after guest floors, before shots
r(" float fastest=0;for(auto& b:shots)fastest=max(fastest,kits[b.id].speed);"," gearTick(dt);\n float fastest=0;for(auto& b:shots)fastest=max(fastest,kits[b.id].speed);")
# bullets through a bridge deck are not "into the heap"
r("{bool inside=stage==RIDGE&&!explosive(b.id)&&b.ttl>0&&b.p.z<pathHeight(b.p)-.05f&&b.p.z>.15f;",
  "{bool inside=stage==RIDGE&&!explosive(b.id)&&b.ttl>0&&b.p.z<pathHeight(b.p)-.05f&&b.p.z>.15f&&b.p.z<ground(b.p)+.6f;")

# render: shake + gear geometry
r(" fpsView=camMode>0&&playView&&!overview&&(runMode()||stage==CLUB);",
  " if(playView&&!overview&&shakeAmp>0&&!fpsView){V o=shakeOffset();cam.x+=o.x;cam.y+=o.y;}\n fpsView=camMode>0&&playView&&!overview&&(runMode()||stage==CLUB);")
r(" eye.z=max(eye.z,pathHeight(eye)+.6f);"," eye.z=max(eye.z,pathHeight(eye)+.6f);if(shakeAmp>0)eye+=shakeOffset()*.6f;")
r(" drawFX();\n for(auto& s:shots){if(s.id<3)continue;"," drawFX();drawGear();\n for(auto& s:shots){if(s.id<3)continue;")
r(" // Additive: muzzle flashes, bright cores of fresh explosions, tracers, sparks.",
  " drawGearSprites();\n // Additive: muzzle flashes, bright cores of fresh explosions, tracers, sparks.")
r("loadTGA(base+L\"assets/fx/Explosion01_5x5.tga\",fxTex[0]);",
  "loadTGA(base+L\"assets/fx/Explosion01_5x5.tga\",fxTex[0]);loadTGA(base+L\"assets/fx/Fireball_8x8.tga\",gearTex[0]);loadTGA(base+L\"assets/fx/Smoke_8x8.tga\",gearTex[1]);loadTGA(base+L\"assets/fx/Flame_8x8.tga\",gearTex[2]);")

# shader: glass panels (mode 60..61) in the additive pass
r(" fabric=mode>=20.?mode-19.:0.;"," fabric=mode>=20.&&mode<60.?mode-19.:0.;")
r(" if(mode>=7.)k=(mode-7.)*pow(max(0.,1.-abs(uv.y)),3.)*(mode<7.03?max(0.,1.-uv.x*uv.x):1.);",
  " if(mode>=7.)k=(mode-7.)*pow(max(0.,1.-abs(uv.y)),3.)*(mode<7.03?max(0.,1.-uv.x*uv.x):1.);\n if(mode>=60.&&mode<70.){float e=max(abs(uv.x),abs(uv.y));frag=vec4(col*(.55+.45*uv.y),(mode-60.)*(.32+.9*smoothstep(.86,1.,e)+.35*pow(max(0.,sin((uv.x-uv.y)*2.6+world.z*.3)),30.)));return;}")

# input: right mouse uses gear, E/R pick it
r(" case WM_LBUTTONUP:"," case WM_RBUTTONDOWN:if(!panel()&&!choosing&&!drawer&&!turning&&!freezeScene)useGear();return 0;\n case WM_LBUTTONUP:")
r(" if(k>='1'&&k<='6'){selectKit(k-'1');return;}"," if(runMode()&&(k=='E'||k=='R')){gearSel=(gearSel+(k=='E'?1:GEARS-1))%GEARS;return;}\n if(k>='1'&&k<='6'){selectKit(k-'1');return;}")

# HUD: gear strip under the F2/F3 row
r(""" else{rect(19,244,325,34,ink,.92);txt(32,267,L"F2   Глубина",cyan,3);txt(161,267,L"F3   Параллакс "+wstring(classic?L"0.18":lens.parallax?L"ВКЛ":L"ВЫКЛ"),classic?gold:cyan,3);}}""",
""" else{rect(19,244,325,34,ink,.92);txt(32,267,L"F2   Глубина",cyan,3);txt(161,267,L"F3   Параллакс "+wstring(classic?L"0.18":lens.parallax?L"ВКЛ":L"ВЫКЛ"),classic?gold:cyan,3);}}
 if(runMode()&&!drawer&&!pauseGame){
 rect(19,282,325,82,ink,.9);
 for(int i=0;i<GEARS;i++){float xx=29+i*45.5f;bool on=i==gearSel;
 rect(xx,290,41,24,on?gearKits[i].color:0x27263a);txt(xx+15,308,n(gearLeft[i]),on?ink:gearLeft[i]?ivory:0x6a6880,3);
 if(gearLeft[i]<gearKits[i].charges)rect(xx,315,41*sat(gearT[i]/gearKits[i].recharge),2,gearKits[i].color);}
 txt(30,337,wstring(gearKits[gearSel].name)+L"   /   "+gearKits[gearSel].hint,gearKits[gearSel].color,3);
 txt(30,357,L"E / R   Выбор       ПКМ   Бросить / поставить",ivory,3);}""")
r('L"WASD   Бег    ЛКМ   Огонь    F   Авто','L"WASD   Бег    ЛКМ   Огонь    ПКМ   Снаряжение    F   Авто')

# version
s=s.replace("/   0.36   /   Crowd","/   0.37   /   Gear").replace("BUILD  0.36","BUILD  0.37").replace("К версии 0.36","К версии 0.37")
p.write_text(s,'utf8');print('ok')

# ---------- test: every gear once, with snapshots ----------
s=open(p,encoding='utf8').read()
TEST=r'''
 if(testing&&strstr(args,"--testgear")){
 auto crowd=[&](V c,int n,float spread){for(int j=0;j<n;j++){Guest g{};g.p=c+V{(j%6-2.5f)*spread,(j/6-2.5f)*spread,0};g.type=1+j%9;g.life=1;g.seed=j*1.37f;guests.push_back(g);}};
 auto setup=[&](bool stop){beginMode(RIDGE);guests.clear();spawnCD=1e9;waveAge=-100;autoFire=false;crowdStop=stop;hero={0,-8,0};aim=pi*.5f;mouseX=.5f;mouseY=.5f;inv=1;hp=100;};
 auto run=[&](float sec,float shotAt,const char* name){bool shot=false;for(float t=0;t<sec;t+=1/120.f){step(1/120.f);inv=1;hp=100;
 if(!shot&&t>=shotAt){render();hud();snap(name);shot=true;}}};
 const char* names[3]={"gear_frag.bmp","gear_cluster.bmp","gear_bomb.bmp"};float snapAt[3]={1.95f,1.35f,1.25f};
 for(int g:{G_FRAG,G_CLUSTER,G_BOMB}){setup(true);crowd({0,0,0},36,.9f);int k0=kills;size_t n0=guests.size();
 gearSel=g;if(!useGearAt({0,0,pathHeight({0,0,0})}))return 180;
 run(4.f,snapAt[g],names[g]);
 log<<"gear "<<g<<" killed "<<(n0-guests.size())<<" kills "<<kills-k0<<" fx "<<fxs.size()<<" debris "<<debris.size()<<endl;
 if(n0-guests.size()<(g==G_BOMB?20u:3u))return 181+g;}
 // Napalm thrown onto the top of a slope runs down into the crowd.
 setup(true);crowd({0,0,0},36,.9f);{size_t n0=guests.size();gearSel=G_NAPALM;useGearAt({0,-2,0});
 run(6.f,1.6f,"gear_napalm.bmp");
 log<<"napalm killed "<<(n0-guests.size())<<" fires "<<fires.size()<<" burning "<<burning.size()<<endl;
 if(n0-guests.size()<4)return 185;}
 // Glass: the crowd piles up behind it, a grenade over the top clears them.
 setup(false);crowd({0,6,0},24,.8f);gearSel=G_GLASS;useGearAt({0,-4,0});
 {int crossed=0;run(5.f,4.9f,"gear_glass.bmp");for(auto& e:guests)if(e.p.y<-4.5f)crossed++;
 log<<"glass walls "<<walls.size()<<" crossed "<<crossed<<" guests "<<guests.size()<<endl;
 if(walls.empty()||crossed>2)return 186;
 size_t n0=guests.size();gearSel=G_FRAG;hero={0,-8,0};useGearAt({0,-2.5f,0});run(3.f,99,"");
 log<<"glass+frag killed "<<(n0-guests.size())<<endl;}
 // Bridge from a raised point down to the floor: walkable, then shot apart.
 setup(true);gearSel=G_BRIDGE;
 if(!buildBridge({0,-8,3},{12,-8,0}))return 187;
 run(2.f,1.9f,"gear_bridge.bmp");
 {float mid=pathHeight({6,-8,0});int alive=0;for(auto& sp:bridges[0].s)alive+=sp.alive;
 log<<"bridge spans "<<alive<<" deck mid "<<mid<<endl;if(mid<1.f)return 188;
 hero={6,-14,0};aim=pi*.5f;selectKit(1);
 for(int i=0;i<120*4;i++){if(i%6==0){V src=hero+Z*1.55f+X*((i/6%9-4)*.8f);shots.push_back({src,Y*kits[1].speed,kits[1].life,kits[1].color,1,999.f,nullptr,src});}step(1/120.f);inv=1;hp=100;}
 int left=0;if(!bridges.empty())for(auto& sp:bridges[0].s)left+=sp.alive;
 run(1.f,.5f,"gear_bridge_hit.bmp");
 log<<"bridge after fire "<<left<<" of "<<alive<<" deck mid "<<pathHeight({6,-8,0})<<endl;if(left>=alive)return 189;}
 // Roller through a crowd.
 setup(true);crowd({0,2,0},36,.9f);{size_t n0=guests.size();gearSel=G_ROLLER;useGearAt({0,0,0});
 run(3.f,.9f,"gear_roller.bmp");log<<"roller killed "<<(n0-guests.size())<<endl;if(n0-guests.size()<8)return 190;}
 // Load: many fires and blasts at once stay cheap.
 setup(true);crowd({0,0,0},36,.9f);
 for(int i=0;i<6;i++){gearLeft[G_BOMB]=gearLeft[G_NAPALM]=1;gearSel=i%2?G_BOMB:G_NAPALM;useGearAt({rnd(-8,8),rnd(-4,8),0});}
 {auto t0=Clock::now();int frames=0;for(int i=0;i<240;i++){step(1/120.f);if(i%2==0){render();frames++;}}glFinish();
 double ms=std::chrono::duration<double,std::milli>(Clock::now()-t0).count()/frames;
 log<<"gear load fx "<<fxs.size()<<" fires "<<fires.size()<<" debris "<<debris.size()<<" "<<ms<<" ms per frame+2 steps"<<endl;}
 return 0;}
'''
a=' if(testing&&strstr(args,"--testspray")){'
assert s.count(a)==1
s=s.replace(a,TEST+a)
open(p,'w',encoding='utf8').write(s);print('test ok')
