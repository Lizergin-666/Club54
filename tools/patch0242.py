# 0.24.2: no chevrons over the hero, auto aim in the facing direction for camera modes, no guest voices.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b):
    global s
    assert s.count(a)==1,a[:80];s=s.replace(a,b)
r(' if(stage!=MENU&&!lab&&!(fpsView&&camMode==2))crown(hero+Z*foot);\n','')
r(' cue(16+choice);voiceWait=', ' if(guestVoices)cue(16+choice);voiceWait=')
r('float heroGrade=0;int camMode=0;','bool guestVoices=false,aimLock=false;V lockPos;float heroGrade=0;int camMode=0;')
r(''' if(fpsView){
 float hit=45;
 for(float t=.5f;t<45;t+=.35f){V q=eyePos+eyeDir*t;if(q.z<pathHeight(q)){hit=t;break;}}
 for(auto& e:guests){V c=e.p+Z*(standing(e)+1);V d=c-eyePos;float t=d.x*eyeDir.x+d.y*eyeDir.y+d.z*eyeDir.z;
 if(t>.3f&&t<hit&&(d-eyeDir*t).len()<.8f)hit=t;}
 target=eyePos+eyeDir*hit;}
 if(autoFire&&!held){''',''' aimLock=false;
 if(fpsView){
 // The mouse only turns the camera. Aim locks on the best guest in front of the hero
 // (cone of ~35 degrees around the view, clear line over the heap).
 float bestScore=1e9;target=hand+dir(lookYaw)*12;
 for(auto& e:guests){V c=e.p+Z*(standing(e)+1);V d=c-hand;float dist=V{d.x,d.y}.len();
 if(dist<.6f||dist>28)continue;
 float a=atan2f(d.y,d.x)-lookYaw,off=fabsf(atan2f(sinf(a),cosf(a)));if(off>.62f)continue;
 bool blocked=false;for(float t=.15f;t<.96f&&!blocked;t+=.08f){V q=hand+d*t;blocked=q.z<pathHeight(q)-.15f;}
 if(blocked)continue;
 float score=off*14+dist*.35f;if(score<bestScore){bestScore=score;target=c;aimLock=true;best=dist;}}
 lockPos=target;}
 if(autoFire&&!held&&!fpsView){''')
r(''' if((held||(autoFire&&best<(stage==RIDGE?8.4f:26.f)))&&fireCD<=0&&stage!=BENCH){''',''' if((held||(autoFire&&(fpsView?aimLock:best<(stage==RIDGE?8.4f:26.f))))&&fireCD<=0&&stage!=BENCH){''')
# Crosshair sits on the locked target in camera modes.
r(''' if(runMode())lootLabels(w,h);
 float x=mouseX*w,y=mouseY*h;rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);return;}''',''' if(runMode())lootLabels(w,h);
 float x=mouseX*w,y=mouseY*h;aimMark(x,y,w,h);rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);return;}''')
r(''' float x=mouseX*w,y=mouseY*h;
 if(!turning&&!overDial(x,y)&&!drawer){rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);}''',''' float x=mouseX*w,y=mouseY*h;aimMark(x,y,w,h);
 if(!turning&&!overDial(x,y)&&!drawer){rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);}''')
i=s.index('void lootLabels(float w,float h){')
s=s[:i]+'''void aimMark(float& x,float& y,float w,float h){
 if(!fpsView)return;x=w*.5f;y=h*.5f;float nx,ny,u;
 if(aimLock&&toScreen(lockPos,nx,ny,u)){x=(nx*.5f+.5f)*w;y=(.5f-ny*.5f)*h;
 for(float j:{-1.f,1.f}){rect(x+j*16-1,y-16,2,10,gold);rect(x+j*16-1,y+6,2,10,gold);rect(x-16,y+j*16-1,10,2,gold);rect(x+6,y+j*16-1,10,2,gold);}}}
'''+s[i:]
f.write_text(s,'utf8');print('ok')
