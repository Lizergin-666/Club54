# 0.24 Chase: Megabonk-style chase camera, climb and slide animations (Quaternius UAL2, CC0),
# slope speed with a dead zone, looser corpses that settle onto the heap.
from pathlib import Path
f = Path('source/club.cpp')
s = f.read_text('utf8')
def r(a, b, count=1):
    global s
    assert s.count(a) >= count and a in s, a[:90]
    s = s.replace(a, b, count)

# --- Extra animation frames: 236..271 climb, 272..287 slide (low LOD guests only, moves.dat)
r('struct Dancer{GLuint va;int nv,ni;vector<Inst> poses[236];V anchors[236][15];V shoes[236][2];} dancers[4];',
  'constexpr int BASEF=236,CLIMBF=236,SLIDEF=272,FRAMES=288;\nstruct Dancer{GLuint va;int nv,ni;vector<Inst> poses[FRAMES];V anchors[FRAMES][15];V shoes[FRAMES][2];} dancers[4];')
r(' vector<short> data(236*d.nv*10);read(data.data(),data.size()*2);read(d.anchors,sizeof(d.anchors));',
  ''' vector<short> data(BASEF*d.nv*10);read(data.data(),data.size()*2);read(d.anchors,BASEF*15*sizeof(V));
 {// Climb and slide frames for the crowd meshes. Without moves.dat they reuse crouch and roll.
 int k=int(&d-dancers);data.resize(size_t(FRAMES)*d.nv*10);bool ok=false;
 if(k>=2){FILE* m=openFile(L"moves.dat");
 if(m){int nv=0,n=0;long skip=0;
 for(int s=0;s<=k-2&&!ok;s++){fseek(m,skip,SEEK_SET);
 if(fread(&nv,4,1,m)!=1||fread(&n,4,1,m)!=1)break;
 if(s<k-2){skip+=8+long(n)*nv*20+long(n)*15*12;continue;}
 ok=nv==d.nv&&n==FRAMES-BASEF&&fread(&data[size_t(BASEF)*d.nv*10],2,size_t(n)*nv*10,m)==size_t(n)*nv*10&&fread(d.anchors[BASEF],12*15,n,m)==size_t(n);}
 fclose(m);}}
 if(!ok)for(int i=BASEF;i<FRAMES;i++){int src=i<SLIDEF?168+(i-CLIMBF)%32:200+(i-SLIDEF)*2;
 copy_n(&data[size_t(src)*d.nv*10],d.nv*10,&data[size_t(i)*d.nv*10]);memcpy(d.anchors[i],d.anchors[src],sizeof(d.anchors[i]));}}''')
r(' for(int f=0;f<236;f++)for(int side=0;side<2;side++){', ' for(int f=0;f<FRAMES;f++)for(int side=0;side<2;side++){')
r(' for(int i=0;i<236;i++){auto& v=d.poses[i];if(v.empty())continue;', ' for(int i=0;i<FRAMES;i++){auto& v=d.poses[i];if(v.empty())continue;')

# Guests pick climb / slide frames by the local grade.
r(''' if(g.roll>0)return 200+clamp(int((1-g.roll/.78f)*36),0,35);
 int start=g.crouched?168:(g.type%3==0?118:90);''', ''' if(g.roll>0)return 200+clamp(int((1-g.roll/.78f)*36),0,35);
 if(g.climb>.97f)return CLIMBF+int(fmodf(g.phase+abs(g.seed)*.31f,1.f)*36)%36;
 if(g.climb<-.74f)return SLIDEF+int(fmodf(clockT*14+abs(g.seed)*5,16.f));
 int start=g.crouched?168:(g.type%3==0?118:90);''')
r(' e.phase=fmodf(e.phase+e.v.len()*dt/(e.crouched?1.95f:3.65f),1.f);',
  ' e.phase=fmodf(e.phase+e.v.len()*dt/(e.climb>.97f?.95f:e.crouched?1.95f:3.65f),1.f);')

# --- Slope speed: one layer barely matters, steep faces slow hard, downhill is faster.
r('float altitude(float height){return .38f+.62f/(1+.24f*max(0.f,height));}',
  'float altitude(float height){return .7f+.3f/(1+.24f*max(0.f,height));}')
r(''' float climb=max(0.f,rise);
 return altitude(h)*(1.f+.46f*sat(-rise*1.6f))*max(.29f,1.f/(1+(npc?1.85f:1.14f)*climb));}''',
  ''' // Dead zone ~11 degrees, then ~-30% at 30 degrees and ~-50% at 45 degrees uphill.
 float climb=max(0.f,rise-.12f);
 return altitude(h)*(1.f+.42f*sat((-rise-.08f)*1.8f))*max(.24f,1.f/(1+(npc?2.6f:1.7f)*climb));}''')

# Hero: climb animation on steep faces (low LOD instanced mesh instead of the posed DJ mesh).
r('int camMode=0;', 'float heroGrade=0;int camMode=0;')
r(''' float rise=(pathHeight(hero+move*.66f)-pathHeight(hero-move*.30f))*.67f;
 float down=sat(-rise*2.f);''', ''' float rise=(pathHeight(hero+move*.66f)-pathHeight(hero-move*.30f))*.67f;
 heroGrade+=((move.len()>.01f?rise:0.f)-heroGrade)*min(1.f,dt*8);
 float down=sat(-rise*2.f);''')
r(''' if(dj&&!showroom)frame=139;
 float h=heightScale(id),w=widthScale(id);''', ''' bool heroClimb=dj&&!showroom&&!classic&&runMode()&&heroGrade>.55f;
 if(dj&&!showroom)frame=heroClimb?CLIMBF+int(fmodf(clockT*1.1f,1.f)*36)%36:139;
 float h=heightScale(id),w=widthScale(id);''')
r(" auto& d=dancers[femaleLook(id)+((showroom||dj||staff||lab||(p-hero).len()<4.f)?0:2)];",
  " auto& d=dancers[femaleLook(id)+(heroClimb?2:(showroom||dj||staff||lab||(p-hero).len()<4.f)?0:2)];")
r(" if(dj&&!showroom){bob=animateDJ(d,u,v);p+=axis*(bob.z*h)-v*(bob.y*w);}",
  " if(dj&&!showroom&&!heroClimb){bob=animateDJ(d,u,v);p+=axis*(bob.z*h)-v*(bob.y*w);}")
r(" if(walking&&!showroom&&!lab&&stage!=BENCH&&stage!=MENU&&frame<200){",
  " if(walking&&!showroom&&!lab&&stage!=BENCH&&stage!=MENU&&frame<200&&!heroClimb){")
r(" if(dj)djFrame=frame;if(dj&&!showroom)djDraw.assign(1,item);else d.poses[frame].push_back(item);return;}",
  " if(dj&&!heroClimb)djFrame=frame;if(dj&&!showroom&&!heroClimb)djDraw.assign(1,item);else d.poses[frame].push_back(item);return;}")

# --- Chase camera (mode 3, first after the top view): far behind, mouse orbits, crosshair centre.
r(''' V eye=camMode==2?hero+Z*(foot+2.05f)+flat*.22f:hero+Z*(foot+1.9f)-look*3.9f+right*1.55f+Z*.3f;
 eye.z=max(eye.z,pathHeight(eye)+.6f);
 buildView(eye,look,camMode==2?80.f:68.f,float(width)/height);''', ''' V eye=camMode==2?hero+Z*(foot+2.05f)+flat*.22f:hero+Z*(foot+1.9f)-look*3.9f+right*1.55f+Z*.3f;
 if(camMode==3){
 // Megabonk-like chase: orbit the hero at 9 m, pull in when the heap blocks the view.
 V target=hero+Z*(foot+1.7f);float dist=9.f;
 for(int i=1;i<=24;i++){float t=dist*i/24;V q=target-look*t;if(q.z<pathHeight(q)+.45f){dist=max(2.2f,t-.6f);break;}}
 eye=target-look*dist;}
 eye.z=max(eye.z,pathHeight(eye)+.6f);
 buildView(eye,look,camMode==2?80.f:camMode==3?72.f:68.f,float(width)/height);''')
r(''' if(camMode==0){lookYaw=aim;lookPitch=-.12f;}
 camMode=(camMode+1)%3;overview=false;''', ''' if(camMode==0){lookYaw=aim;lookPitch=-.12f;}
 // Order: top -> chase -> shoulder -> first person -> top.
 camMode=camMode==0?3:camMode==3?1:camMode==1?2:0;overview=false;
 if(camMode==3)lookPitch=-.38f;else if(camMode==1)lookPitch=-.12f;''')
r('lookPitch=clamp(lookPitch-(py-cy)*.0024f,-1.3f,1.f);', 'lookPitch=clamp(lookPitch-(py-cy)*.0024f,camMode==3?-1.25f:-1.3f,camMode==3?.45f:1.f);')

# Tests follow the new order.
r(''' action(VK_F7);if(camMode!=1)return 81;
 for(int i=0;i<3;i++)step(1.f/120);render();hud();snap("view_shoulder.bmp");''', ''' action(VK_F7);if(camMode!=3)return 80;
 for(int i=0;i<3;i++)step(1.f/120);render();hud();snap("view_chase.bmp");
 action(VK_F7);if(camMode!=1)return 81;
 for(int i=0;i<3;i++)step(1.f/120);render();hud();snap("view_shoulder.bmp");''')
r(' action(VK_F7);action(VK_F7);if(camMode!=1)return 84;', ' action(VK_F7);action(VK_F7);action(VK_F7);if(camMode!=1)return 84;')

# --- Looser corpses: free limbs keep falling until supported, settle longer before freezing.
r(''' if(b.s.x[j].z<radius[j]+.002f){v.x*=.68f;v.y*=.68f;contact=true;}
 if(v.z>b.vel[j].z+.025f)contact=true;
 b.vel[j]=v*(b.age>.58f?.919f:.989f);energy+=dot3(v,v);}
 if(contact&&energy<1.45f)b.quiet+=dt;else b.quiet=0;
 if((b.quiet>.15f&&b.age>.45f)||(b.age>2.25f&&contact&&energy<10.f)){''', ''' bool touch=b.s.x[j].z<radius[j]+.002f||v.z>b.vel[j].z+.025f;
 if(b.s.x[j].z<radius[j]+.002f){v.x*=.68f;v.y*=.68f;}
 if(touch)contact=true;
 // Supported points lose energy fast; hanging limbs keep sagging under gravity.
 b.vel[j]=v*(b.age<.58f?.989f:touch?.94f:.988f);energy+=dot3(v,v);}
 if(contact&&energy<1.2f)b.quiet+=dt;else b.quiet=0;
 if((b.quiet>.45f&&b.age>1.3f)||(b.age>4.5f&&contact&&energy<10.f)){''')
r(' for(int i=0;i<15;i++){b.vel[i].z-=dt*13.5f;b.s.x[i]+=b.vel[i]*dt;}extents(b.s);}', ' for(int i=0;i<15;i++){b.vel[i].z-=dt*(b.age>.4f&&i!=0&&i<9?19.f:13.5f);b.s.x[i]+=b.vel[i]*dt;}extents(b.s);}')
r(' if(physical&&active.size()<52){drop(g,push,style);return;}', ' if(physical&&active.size()<72){drop(g,push,style);return;}')

# Version
r('L"0.23",gold', 'L"0.24",gold'); r('К версии 0.23', 'К версии 0.24'); r('BUILD  0.23', 'BUILD  0.24')
r('0.23   /   Impact', '0.24   /   Chase')
f.write_text(s, 'utf8')
print('ok')

# --testchase was added by hand after this script (see source).
