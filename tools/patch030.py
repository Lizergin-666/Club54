# 0.30: laser from the muzzle to the surface point under the cursor; auto fire along the beam;
# bullets fly to the walls with a longer fading trail.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('bool laserOn=false,hoverOn=false;V laserA,laserB,hoverPos;','bool laserOn=false,hoverOn=false;V laserA,laserB,hoverPos,muzzle,cursorHit;')
# Muzzle-height aim origin (about where the gun is).
r(' V hand=hero+Z*(1.2f+foot),target=planePoint((mouseX*2-1)*cw,(mouseY*2-1)*ch,1);',
  ' V hand=stage==BENCH?hero+Z*(1.2f+foot):hero+Z*(1.42f+foot)+dir(aim)*.55f,target=planePoint((mouseX*2-1)*cw,(mouseY*2-1)*ch,1);')
# Cursor finds the surface point (floor or heap) under it.
r(''' target=hoverOn?hoverPos:planePoint((mouseX*2-1)*cw,(mouseY*2-1)*ch,foot+1.2f);''',''' {// Walk down the cursor's view line until it meets the floor or the heap.
 float sx=(mouseX*2-1)*cw,sy=(mouseY*2-1)*ch;cursorHit=planePoint(sx,sy,0);
 for(float z=14;z>0;z-=.06f){V q=planePoint(sx,sy,z);if(pathHeight(q)>=z){cursorHit=q;cursorHit.z=z;break;}}}
 target=hoverOn?hoverPos:cursorHit;''')
# Top view auto fire: shoot when a guest is on the beam, never retarget away from the cursor.
r(''' if(autoFire&&!held&&!fpsView&&!hoverOn){for(auto& e:guests)''',''' if(autoFire&&!held&&!fpsView&&stage==RIDGE&&!hoverOn){
 V u=(target-hand);u.z=0;u=u.unit();
 for(auto& e:guests){V q=e.p-hand;q.z=0;float along=q.x*u.x+q.y*u.y;if(along<0||along>26)continue;
 float off=fabsf(q.x*u.y-q.y*u.x);if(off<.7f)best=min(best,along);}}
 if(autoFire&&!held&&!fpsView&&stage!=RIDGE&&!hoverOn){for(auto& e:guests)''')
# Beam: ends on the target (cursor point) or where the heap blocks it.
r(''' V u=delta.unit();float reach=hoverOn?delta.len():28.f,t=.3f;
 for(;t<reach;t+=.12f){V q=hand+u*t;if(q.z<pathHeight(q)-.05f)break;}
 laserA=hand+u*.35f;laserB=hand+u*min(t,reach);}''',''' V u=delta.unit();float reach=delta.len(),t=.2f;
 for(;t<reach-.15f;t+=.1f){V q=hand+u*t;if(q.z<pathHeight(q)-.05f)break;}
 laserA=hand;laserB=hand+u*min(t,reach);}''')
# Draw the beam after the hero so it starts at the drawn muzzle.
r(''' if(laserOn&&!fpsView&&playView&&stage!=BENCH){
 glowLine(laserA,laserB,.05f,0xff2a3a,.75f);spot(laserB,.22f,0xff3040,.95f);
 if(hoverOn){spot(hoverPos-Z*(1-.03f),.62f,0xff3b4a,.95f);spot(hoverPos+Z*.1f,.55f,0xff3b4a,.32f);}}
 if(!lab&&!(fpsView&&camMode==2))person(hero+Z*foot,aim,10,sinf(clockT*14)*heroSpeed/7.6f,0,0,false,true);''',''' if(!lab&&!(fpsView&&camMode==2))person(hero+Z*foot,aim,10,sinf(clockT*14)*heroSpeed/7.6f,0,0,false,true);
 if(laserOn&&!fpsView&&playView&&stage!=BENCH){
 V a=(muzzle-hero).len()<3?muzzle:laserA;
 glowLine(a,laserB,.05f,0xff2a3a,.75f);spot(laserB,.22f,0xff3040,.95f);
 if(hoverOn){spot(hoverPos-Z*(1-.03f),.62f,0xff3b4a,.95f);spot(hoverPos+Z*.1f,.55f,0xff3b4a,.32f);}}''')
r(''' if(flash>0){spot(hand+gu*len,1.28,kit.color,flash*18);''',''' muzzle=hand+gu*len;
 if(flash>0){spot(hand+gu*len,1.28,kit.color,flash*18);''')
# Bullets: reach the walls; trail 30% longer, bright at the head, fading to nothing, never behind the muzzle.
r('struct Shot{V p,v;float ttl;int color,id;float travel;shared_ptr<int> left{};};','struct Shot{V p,v;float ttl;int color,id;float travel;shared_ptr<int> left{};V from{};};')
r(' shots.push_back({source,(d+Z*slope)*kit.speed,kit.life,kit.color,gun,explosive(gun)?distance:999.f,left});}',' shots.push_back({source,(d+Z*slope)*kit.speed,kit.life,kit.color,gun,explosive(gun)?distance:999.f,left,source});}')
r(' {L"Пистолет",0xffe9bf,.20f,42,1,.084f},',' {L"Пистолет",0xffe9bf,.20f,42,2.f,.084f},')
r(' {L"Калаш",0xffb043,.083f,141,.28f,.074f},',' {L"Калаш",0xffb043,.083f,141,.62f,.074f},')
r(' {L"Дробовик",0xff7650,.58f,108,.12f,.091f},',' {L"Дробовик",0xff7650,.58f,108,.8f,.091f},')
r(''' streak(s.p-d*2.2f,s.p,.16f,s.color,.55f);streak(s.p-d*1.1f,s.p,.05f,0xfff6e0,.95f);}''',''' float len=min(2.9f,(s.p-s.from).len());
 for(int k=0;k<5;k++){float a0=len*k/5,a1=len*(k+1)/5,fade=1-k/5.f;
 streak(s.p-d*a1,s.p-d*a0,.16f*(1-.12f*k),s.color,.55f*fade*fade);
 if(k<3)streak(s.p-d*(a1*.55f),s.p-d*(a0*.55f),.05f,0xfff6e0,.95f*fade);}}''')
# Shotgun knockback must not grow with the longer life.
r('shove((kits[2].life-b.ttl)*speed)','shove(min(.12f,kits[2].life-b.ttl)*speed)')
r('L"0.29",gold','L"0.30",gold');r('К версии 0.29','К версии 0.30');r('BUILD  0.29','BUILD  0.30');r('0.29   /   Clear','0.30   /   Beam')
f.write_text(s,'utf8');print('ok')
