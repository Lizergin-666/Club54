# 0.25 Swarm: Mixamo crawl / trip / slip / stand-up in the crowd, living pyramids, far LOD crowd.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b):
    global s
    assert s.count(a)==1,a[:90];s=s.replace(a,b)

# Frame layout (moves.dat): climb 236, slide 272, crawl 288, trip 318, slip 348, stand 376.
r('constexpr int BASEF=236,CLIMBF=236,SLIDEF=272,FRAMES=288;',
  'constexpr int BASEF=236,CLIMBF=236,SLIDEF=272,CRAWLF=288,TRIPF=318,SLIPF=348,STANDF=376,FRAMES=412;\nconstexpr float TRIPT=2.6f;bool farLOD=true;')
r('} dancers[4];','} dancers[6];')
r(' for(auto& d:dancers){\n read(&d.nv,4);read(&d.ni,4);',' for(int dn=0;dn<4;dn++){auto& d=dancers[dn];\n read(&d.nv,4);read(&d.ni,4);')
r(''' if(!ok)for(int i=BASEF;i<FRAMES;i++){int src=i<SLIDEF?168+(i-CLIMBF)%32:200+(i-SLIDEF)*2;''',
  ''' if(!ok)for(int i=BASEF;i<FRAMES;i++){int src=i>=SLIDEF&&i<CRAWLF?200+(i-SLIDEF)*2:168+(i-BASEF)%32;''')
# Far LOD meshes: dancers[4..5] from far.dat (fallback: share the low meshes).
r(''' fclose(f);BindVertexArray(0);
 f=openFile(L"plate.bmp");''',''' fclose(f);
 {FILE* g=openFile(L"far.dat");
 for(int sex=0;sex<2;sex++){auto& d=dancers[4+sex];auto& low=dancers[2+sex];
 memcpy(d.anchors,low.anchors,sizeof(d.anchors));memcpy(d.shoes,low.shoes,sizeof(d.shoes));
 int nv=0,ni=0;vector<unsigned short> ix;vector<short> data;
 bool ok=g&&fread(&nv,4,1,g)==1&&fread(&ni,4,1,g)==1&&nv>0&&nv<32000&&ni>0&&ni<150000;
 if(ok){ix.resize(ni);data.resize(size_t(FRAMES)*nv*10);
 ok=fread(ix.data(),2,ni,g)==size_t(ni)&&fread(data.data(),2,data.size(),g)==data.size();}
 if(!ok){d.va=low.va;d.nv=low.nv;d.ni=low.ni;farLOD=false;continue;}
 d.nv=nv;d.ni=ni;GenVertexArrays(1,&d.va);BindVertexArray(d.va);
 GLuint vb,eb;GenBuffers(1,&eb);BindBuffer(GL_ELEMENT_ARRAY_BUFFER,eb);
 BufferData(GL_ELEMENT_ARRAY_BUFFER,ix.size()*2,ix.data(),GL_STATIC_DRAW);
 GenBuffers(1,&vb);BindBuffer(GL_ARRAY_BUFFER,vb);BufferData(GL_ARRAY_BUFFER,data.size()*2,data.data(),GL_STATIC_DRAW);
 for(int i:{0,1,7}){EnableVertexAttribArray(i);VertexAttribPointer(i,i==7?1:3,GL_SHORT,false,20,(void*)(size_t)(i==7?12:i*6));}
 EnableVertexAttribArray(8);VertexAttribPointer(8,3,GL_SHORT,false,20,(void*)14);
 BindBuffer(GL_ARRAY_BUFFER,ib);
 EnableVertexAttribArray(9);VertexAttribPointer(9,3,GL_FLOAT,false,sizeof(Inst),(void*)64);VertexAttribDivisor(9,1);
 for(int i=2;i<=6;i++){EnableVertexAttribArray(i);VertexAttribPointer(i,i==6?4:3,GL_FLOAT,false,sizeof(Inst),(void*)(size_t)((i-2)*12));VertexAttribDivisor(i,1);}}
 if(g)fclose(g);}
 BindVertexArray(0);
 f=openFile(L"plate.bmp");''')

# Guest state: trip timer/kind, height of the guest we stand on.
r('bool crouched=false;float paint=0,sole=-1,vertical=0;};','bool crouched=false;float paint=0,sole=-1,vertical=0,trip=0,mount=-1;int tripKind=0;};')
r(''' if(g.roll>0)return 200+clamp(int((1-g.roll/.78f)*36),0,35);
 if(g.climb>.97f)''',''' if(g.roll>0)return 200+clamp(int((1-g.roll/.78f)*36),0,35);
 if(g.trip>0){float el=TRIPT-g.trip;int f0=g.tripKind?SLIPF:TRIPF,n0=g.tripKind?28:30;
 if(el<1.f)return f0+min(n0-1,int(el*n0));if(el<1.4f)return f0+n0-1;return STANDF+min(35,int((el-1.4f)/1.2f*36));}
 if(g.mount>0)return CLIMBF+int(fmodf(clockT*1.3f+abs(g.seed),1.f)*36)%36;
 if(g.crouched&&g.climb<=.97f)return CRAWLF+int(fmodf(g.phase+abs(g.seed)*.31f,1.f)*30)%30;
 if(g.climb>.97f)''')
r('''void slopeMotion(Guest& e,V towards,float base,float dt){
 float h=ground(e.p);''','''void slopeMotion(Guest& e,V towards,float base,float dt){
 if(e.trip>0){
 // Mixamo trip/slip, a short lie on the heap, then stand up. Only the first moment carries momentum.
 e.trip=max(0.f,e.trip-dt);float el=TRIPT-e.trip;e.crouched=false;e.roll=0;
 e.v=el<.55f?(e.tripKind?towards*-.9f:towards*1.5f)*(1-el/.55f):V{};e.pace=0;return;}
 float h=ground(e.p);''')
r(''' if(delta<-.67f&&e.climb<-.32f&&e.pace>2.8f&&e.cool<=0&&h>.75f){
 e.roll=.78f;e.cool=2.6f;e.rollDir=towards;}''',''' if(delta<-.67f&&e.climb<-.32f&&e.pace>2.8f&&e.cool<=0&&h>.75f){
 if(rnd(0,1)<.35f){e.trip=TRIPT;e.tripKind=1;e.cool=4;return;}
 e.roll=.78f;e.cool=2.6f;e.rollDir=towards;}
 // Rough steep ground trips a climber now and then.
 if(e.climb>.55f&&e.cool<=0&&e.roll<=0&&rnd(0,1)<dt*.07f){e.trip=TRIPT;e.tripKind=0;e.cool=5;return;}''')
r(' e.phase=fmodf(e.phase+e.v.len()*dt/(e.climb>.97f?.95f:e.crouched?1.95f:3.65f),1.f);',
  ' e.phase=fmodf(e.phase+e.v.len()*dt/(e.climb>.97f?.95f:e.crouched?.8f:3.65f),1.f);')

# Living pyramid: guests that want to go up step onto the heads of guests ahead of them.
r(''' static int head[80*64],link[1024];fill(begin(head),end(head),-1);''',''' static int head[80*64],link[4096];static float mountTo[4096];fill(begin(head),end(head),-1);
 auto wantsUp=[&](const Guest& e){return e.trip<=0&&e.roll<=0&&(e.climb>.55f||((hero-e.p).len()<6.f&&foot-standing(e)>.9f));};''')
r(''' auto& e=guests[i];if(crowdStop||ice>0)continue;V d=hero-e.p;float dist=d.len();''',''' auto& e=guests[i];mountTo[i]=-1;if(i>=4096||crowdStop||ice>0)continue;V d=hero-e.p;float dist=d.len();''')
r('''slopeMotion(e,d.unit(),base,dt);}
 e.p+=e.v*dt;e.angle=atan2f(e.v.y,e.v.x);''','''slopeMotion(e,d.unit(),base,dt);}
 if(e.mount>0)e.v=e.v*.45f;
 e.p+=e.v*dt;if(e.v.len()>.05f)e.angle=atan2f(e.v.y,e.v.x);''')
r(''' V q=p-guests[j].p;float len=q.len();if(len<.81&&len>.0001){V diff=q*(min(.0125f,(.81f-len)*.22f)/len);p+=diff;guests[j].p+=diff*-1;}}''',''' auto& o=guests[j];V q=p-o.p;float len=q.len();
 float dz=standing(e)-standing(o);
 // Stacked guests do not shove each other sideways.
 if(fabsf(dz)<.85f&&len<.81&&len>.0001){V diff=q*(min(.0125f,(.81f-len)*.22f)/len);p+=diff;o.p+=diff*-1;}
 if(stage==RIDGE&&len<.6f){
 V ti=hero-p,tj=hero-o.p;
 if(wantsUp(e)&&-(q.x*ti.x+q.y*ti.y)>0&&dz<.5f)mountTo[i]=max(mountTo[i],standing(o)+1.3f);
 if(wantsUp(o)&&(q.x*tj.x+q.y*tj.y)>0&&dz>-.5f)mountTo[j]=max(mountTo[j],standing(e)+1.3f);}}''')
r(''' if(stage!=BENCH)for(auto& e:guests)e.sole=followFloor(e.sole,floorGoal(e.p,crowdStop||ice>0?V{}:e.v.unit(),max(0.f,e.sole)),e.vertical,dt);''',''' if(stage!=BENCH)for(int i=0;i<int(guests.size());i++){auto& e=guests[i];
 float goal=floorGoal(e.p,crowdStop||ice>0?V{}:e.v.unit(),max(0.f,e.sole));
 float top=i<4096?mountTo[i]:-1.f;
 e.mount=top>goal+.3f&&top<pathHeight(e.p)+4.f?top:-1.f;
 if(e.mount>0)goal=e.mount;
 // Losing the guest underneath drops a climber hard enough to trip.
 if(e.sole-goal>1.6f&&e.trip<=0&&stage==RIDGE){e.trip=TRIPT;e.tripKind=0;}
 e.sole=followFloor(e.sole,goal,e.vertical,dt);}''')

# Far LOD in person(): coarse mesh, no foot fitting.
r(" auto& d=dancers[femaleLook(id)+(heroClimb?2:(showroom||dj||staff||lab||(p-hero).len()<4.f)?0:2)];",
  ''' bool farMesh=farLOD&&!dj&&!staff&&!showroom&&!lab&&walking&&(fpsView?(p-eyePos).len()>20.f:guests.size()>300&&(p-hero).len()>12.f);
 auto& d=dancers[femaleLook(id)+(farMesh?4:heroClimb?2:(showroom||dj||staff||lab||(p-hero).len()<4.f)?0:2)];''')
r(" if(walking&&!showroom&&!lab&&stage!=BENCH&&stage!=MENU&&frame<200&&!heroClimb){",
  " if(walking&&!showroom&&!lab&&stage!=BENCH&&stage!=MENU&&frame<200&&!heroClimb&&!farMesh){")

# Version
r('L"0.24",gold','L"0.25",gold');r('К версии 0.24','К версии 0.25');r('BUILD  0.24','BUILD  0.25');r('0.24   /   Chase','0.25   /   Swarm')
f.write_text(s,'utf8');print('ok')
