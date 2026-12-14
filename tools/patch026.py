# 0.26: Kalashnikov mode (piercing, endless one-side waves), Halo camera (offset left, wheel zoom), footsteps, zombie growls.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('int camMode=0;','int camMode=0;float camDist=4.5f;')
# Sound: more voices, gain, new slots.
r('Voice voices[12];vector<short> bank[20];','Voice voices[24];vector<short> bank[34];')
r('L"voice0",L"voice1",L"voice2",L"voice3"};\n for(int i=0;i<20;i++)',
  'L"voice0",L"voice1",L"voice2",L"voice3",\n L"step0",L"step1",L"step2",L"step3",L"growl0",L"growl1",L"growl2",L"growl3",L"growl4",L"growl5",L"growl6",L"growl7",L"growl8",L"growl9"};\n for(int i=0;i<34;i++)')
r('void cue(int k){','void cue(int k,float gain){')
r(' memcpy(v.buf,bank[k].data(),2*count);',' if(gain>=.999f)memcpy(v.buf,bank[k].data(),2*count);else for(int i=0;i<count;i++)v.buf[i]=short(bank[k][i]*gain);')
r('void cue(int);void clean();','void cue(int,float=1.f);void clean();')
# Kalashnikov: kill everything on the line, never stop on bodies or the heap.
r(''' bool gone=guests[next].life<=3;
 hitGuest(next,b.id,forward*(b.id==2?shove((kits[2].life-b.ttl)*speed):b.id==0?2.8f:.48f),b.id==2||b.id==4?3:1);''',''' bool gone=guests[next].life<=3;
 hitGuest(next,b.id,forward*(b.id==2?shove((kits[2].life-b.ttl)*speed):b.id==0?2.8f:b.id==1?1.6f:.48f),b.id==1?max(1,guests[next].life):b.id==2||b.id==4?3:1);
 if(b.id==1){if(++pierced>400)b.ttl=0;continue;}''')
r(' while(b.ttl>0){\n int next=-1;float nearest=10;',' int pierced=0;\n while(b.ttl>0){\n int next=-1;float nearest=10;')
r(' if(stage!=RIDGE&&b.ttl>0&&b.p.z<ground(b.p)){',' if(stage!=RIDGE&&b.id!=1&&b.ttl>0&&b.p.z<ground(b.p)){')
# Endless waves from one side, twice the people, 1.5x running speed.
r(''' waveAge+=dt;if(waveAge>=waveDuration)advanceWave();
 spawnCD-=dt;
 if(waveAge<26&&spawnCD<=0&&guests.size()<500){addGuest();spawnCD=1.f/8.4f;}''',''' if(!akMode()){waveAge+=dt;if(waveAge>=waveDuration)advanceWave();}
 spawnCD-=dt;
 if((akMode()||waveAge<26)&&spawnCD<=0&&guests.size()<(akMode()?1000u:500u)){addGuest();spawnCD=1.f/(akMode()?16.8f:8.4f);}''')
r(''' else if(stage==FIGHT){spawnCD-=dt;if(spawnCD<=0&&guests.size()<500){addGuest();spawnCD=1.f/min(18.f,2.5f+age*.077f);}}''',''' else if(stage==FIGHT){spawnCD-=dt;if(spawnCD<=0&&guests.size()<(akMode()?1000u:500u)){addGuest();spawnCD=(akMode()?.5f:1.f)/min(18.f,2.5f+age*.077f);}}''')
r('void advanceWave(){wave++;waveAge=0;spawnCD=0;}','void advanceWave(){wave++;waveAge=0;spawnCD=0;}\n// Kalashnikov mode: picking the AK keeps the current side flowing with double crowd at 1.5x speed.\nbool akMode(){return gun==1&&(stage==RIDGE||stage==FIGHT);}')
r(''' e.v=d.unit()*((e.type==0?2.15f:3.1f+.19f*e.type)*min(1.27f,1+age*.002f));''',''' e.v=d.unit()*((e.type==0?2.15f:3.1f+.19f*e.type)*min(1.27f,1+age*.002f)*(akMode()?1.5f:1.f));''')
r('float base=stage==RIDGE?4.55f:e.v.len();','float base=stage==RIDGE?4.55f*(akMode()?1.5f:1.f):e.v.len();')
r('''L"ВОЛНА "+n(wave)+where+L"    "+n(int(ceil(waveDuration-waveAge)))+L" с",waveAge>31?pink:gold);''',
  '''L"ВОЛНА "+n(wave)+where+(akMode()?wstring(L"    КАЛАШ  БЕЗ ПЕРЕРЫВА"):L"    "+n(int(ceil(waveDuration-waveAge)))+L" с"),akMode()||waveAge>31?pink:gold);''')
# Halo camera: behind and to the left of the hero, wheel moves it closer or further.
r(''' if(camMode==3){
 // Megabonk-like chase''',''' if(camMode==4){
 // Halo-like: over the hero's left side, distance on the mouse wheel; pulls in when the heap blocks.
 V target=hero+Z*(foot+1.75f);V offset=right*(-.95f)+Z*.15f;float dist=camDist;
 for(int i=1;i<=24;i++){float t=dist*i/24;V q=target+offset*(t/dist)-look*t;if(q.z<pathHeight(q)+.45f){dist=max(1.6f,t-.5f);break;}}
 eye=target+offset*min(1.f,dist/2.f)-look*dist;}
 if(camMode==3){
 // Megabonk-like chase''')
r('buildView(eye,look,camMode==2?80.f:camMode==3?72.f:68.f,','buildView(eye,look,camMode==2?80.f:camMode>=3?72.f:68.f,')
r(''' // Order: top -> chase -> shoulder -> first person -> top.
 camMode=camMode==0?3:camMode==3?1:camMode==1?2:0;overview=false;
 if(camMode==3)lookPitch=-.38f;''',''' // Order: top -> chase -> halo -> shoulder -> first person -> top.
 camMode=camMode==0?3:camMode==3?4:camMode==4?1:camMode==1?2:0;overview=false;
 if(camMode==3)lookPitch=-.38f;else if(camMode==4)lookPitch=-.2f;''')
r('camMode==3?-1.25f:-1.3f,camMode==3?.45f:1.f);','camMode>=3?-1.25f:-1.3f,camMode>=3?.45f:1.f);')
r(''' case WM_MOUSEWHEEL:if(''',''' case WM_MOUSEWHEEL:if(camMode==4&&fpsView){camDist=clamp(camDist*(GET_WHEEL_DELTA_WPARAM(k)>0?.86f:1.16f),1.8f,14.f);return 0;}
 if(''')
# Footsteps and growls in step().
r(''' advanceFX(dt);dashCD-=dt;fireCD-=dt;inv-=dt;cleanCD-=dt;''',''' advanceFX(dt);dashCD-=dt;fireCD-=dt;inv-=dt;cleanCD-=dt;
 if(runMode()||stage==CLUB){
 static float stepT=0,growlT=0;static int stepK=0;
 // Hero footsteps: one boot step per stride, quieter on the top camera.
 if(heroSpeed>1.f&&!turning){stepT-=dt*heroSpeed/7.6f;if(stepT<=0){stepT=.3f;cue(20+(stepK++%4),fpsView?.55f:.35f);}}else stepT=0;
 // Zombie growls: only some guests growl, volume falls with distance from the hero.
 growlT-=dt;if(growlT<=0&&!guests.empty()&&!crowdStop&&ice<=0){
 growlT=rnd(.25f,.6f)*max(.35f,1.f-guests.size()/400.f);
 auto& g=guests[rng()%guests.size()];
 if(int(abs(g.seed)*1000)%5<2){float d=(g.p-hero).len();float gain=.95f*powf(sat(1-d/32.f),2.f);
 if(gain>.04f)cue(24+int(abs(g.seed)*7919)%10,gain);}}}''')
# testviews: halo stop in the F7 cycle.
r(''' for(int i=0;i<3;i++)step(1.f/120);render();hud();snap("view_chase.bmp");
 action(VK_F7);if(camMode!=1)return 81;''',''' for(int i=0;i<3;i++)step(1.f/120);render();hud();snap("view_chase.bmp");
 action(VK_F7);if(camMode!=4)return 86;
 for(int i=0;i<3;i++)step(1.f/120);render();hud();snap("view_halo.bmp");
 camDist=2.2f;render();hud();snap("view_halo_near.bmp");camDist=11;render();hud();snap("view_halo_far.bmp");camDist=4.5f;
 action(VK_F7);if(camMode!=1)return 81;''')
r(''' action(VK_F7);action(VK_F7);action(VK_F7);if(camMode!=1)return 84;''',''' action(VK_F7);action(VK_F7);action(VK_F7);action(VK_F7);if(camMode!=1)return 84;''')
r(''' action(VK_F6);action(VK_F7);action(VK_F7);if(camMode!=0||hudOff)return 85;
 action(VK_F7);action(VK_F7);''',''' action(VK_F6);action(VK_F7);action(VK_F7);if(camMode!=0||hudOff)return 85;
 action(VK_F7);action(VK_F7);action(VK_F7);''')
# Kalashnikov test: piercing count and endless spawn.
r(' if(testing&&strstr(args,"--teststress")){',''' if(testing&&strstr(args,"--testak")){
 beginMode(RIDGE);autoFire=false;selectKit(1);
 for(int i=0;i<120*20;i++){step(1.f/120);inv=1;hp=100;}
 int crowd=int(guests.size());float w0=waveAge;
 guests.clear();for(int i=0;i<12;i++){addGuest(true);guests.back().p=hero+dir(aim)*(2.f+i*1.1f);guests.back().life=3;}
 crowdStop=true;fireKit(hero+Z*(foot+1.2f),dir(aim)*20);int before=int(guests.size());for(int i=0;i<120;i++)step(1.f/120);
 log<<"ak crowd after 20s "<<crowd<<" waveAge "<<w0<<" wave "<<wave<<" line killed "<<before-int(guests.size())<<" of 12"<<endl;return 0;}
 if(testing&&strstr(args,"--teststress")){''')
r('L"0.25",gold','L"0.26",gold');r('К версии 0.25','К версии 0.26');r('BUILD  0.25','BUILD  0.26');r('0.25   /   Swarm','0.26   /   Kalash')
f.write_text(s,'utf8');print('ok')
