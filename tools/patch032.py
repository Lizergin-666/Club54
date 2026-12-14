# 0.32 part 1: always fullscreen, god mode, ring crosshair, steady aim modes.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('bool settingsOpen=false;','bool settingsOpen=false;int aimMode=0;bool godMode=true;V smoothHit{};bool smoothInit=false;')
# God mode.
r('contacts++;inv=.57;if(advanceRun()){hp-=8;if(hp<=0){stage=END;return;}}}','contacts++;inv=.57;if(advanceRun()&&!godMode){hp-=8;if(hp<=0){stage=END;return;}}}')
r('if(stage==FIGHT&&dist<.75&&inv<=0){inv=.57;hp-=10;if(hp<=0){stage=END;return;}}','if(stage==FIGHT&&dist<.75&&inv<=0){inv=.57;if(!godMode){hp-=10;if(hp<=0){stage=END;return;}}}')
# Fullscreen on start.
r(' ShowWindow(win,SW_SHOW);UpdateWindow(win);',' ShowWindow(win,SW_SHOW);UpdateWindow(win);if(!testing)fullscreen();')
# Ring crosshair.
r('''void redDot(float x,float y){
 auto p=rgb(0xff2436);''','''void redDot(float x,float y){
 auto p=rgb(0xff2436);
 // Thin ring with four short ticks around the dot.
 glLineWidth(1.6f);glColor4f(p.x,p.y,p.z,.85f);glBegin(GL_LINE_LOOP);for(int i=0;i<32;i++)glVertex2f(x+12*cosf(i*pi/16),y+12*sinf(i*pi/16));glEnd();
 glBegin(GL_LINES);for(int i=0;i<4;i++){float c=cosf(i*pi/2),q=sinf(i*pi/2);glVertex2f(x+c*15,y+q*15);glVertex2f(x+c*20,y+q*20);}glEnd();glLineWidth(1);''')
# Aim modes.
r(''' if(stage==RIDGE&&!fpsView){
 // The guest under the cursor is a target only with a clear line over the heap.''',''' if(stage==RIDGE&&!fpsView&&aimMode==0){
 // Steady aim: direction comes only from the cursor on the plane at gun height, so the beam never jumps sideways.
 // Guests standing on that line get the barrel tilted to them (pitch only).
 V pp=planePoint((mouseX*2-1)*cw,(mouseY*2-1)*ch,hand.z);V u=pp-hand;u.z=0;float far_=max(.5f,u.len());u=u.unit();
 target=hand+u*far_;cursorHit=pp;float nearest=1e9;
 for(auto& e:guests){V c=e.p+Z*(standing(e)+1);V q=c-hand;float along=q.x*u.x+q.y*u.y;if(along<.4f||along>30)continue;
 float off=fabsf(q.x*u.y-q.y*u.x);if(off>.55f||along>=nearest)continue;
 bool blocked=false;for(float t=.08f;t<.95f&&!blocked;t+=.06f){V w=hand+q*t;blocked=w.z<pathHeight(w)-.1f;}
 if(!blocked){nearest=along;target=hand+u*along+Z*(c.z-hand.z);}}
 }
 if(stage==RIDGE&&!fpsView&&aimMode!=0){
 // The guest under the cursor is a target only with a clear line over the heap.''')
r(''' target=hoverOn?hoverPos:cursorHit;
 }''',''' if(aimMode==1){// Surface point, softened so the beam glides instead of hopping between bodies.
 if(!smoothInit||(smoothHit-cursorHit).len()>6){smoothHit=cursorHit;smoothInit=true;}
 smoothHit=smoothHit+(cursorHit-smoothHit)*(1-expf(-dt*9));cursorHit=smoothHit;}
 target=hoverOn&&aimMode==2?hoverPos:cursorHit;
 }''')
# Laser reach in steady mode: the whole room (until it meets the heap).
r(''' V u=delta.unit();float reach=delta.len(),t=.2f;''',''' V u=delta.unit();float reach=aimMode==0&&!hoverOn?30.f:delta.len(),t=.2f;''')
# Settings: + ПРИЦЕЛ, БЕССМЕРТИЕ.
r('int rows(){return slotsOpen?SLOTS+1:settingsOpen?5:','int rows(){return slotsOpen?SLOTS+1:settingsOpen?7:')
r(' if(settingsOpen){if(focus==4){settingsOpen=false;focus=3;}else nudgeVideo(focus,1);return;}',' if(settingsOpen){if(focus==6){settingsOpen=false;focus=3;}else nudgeVideo(focus,1);return;}')
r(' if(panel()&&settingsOpen&&focus<4&&(k==VK_LEFT||k==VK_RIGHT)){',' if(panel()&&settingsOpen&&focus<6&&(k==VK_LEFT||k==VK_RIGHT)){')
r(' if(row==2)satV=clamp(roundf((satV+.05f*d)*20)/20,0.f,2.f);',' if(row==2)satV=clamp(roundf((satV+.05f*d)*20)/20,0.f,2.f);\n if(row==4)aimMode=(aimMode+3+d)%3;\n if(row==5)godMode=!godMode;')
r(''':i==3?L"МЫШЬ        <   "+n(int(roundf(mouseSens*100)))+L"%   >":wstring(L"НАЗАД")):''',''':i==3?L"МЫШЬ        <   "+n(int(roundf(mouseSens*100)))+L"%   >":i==4?L"ПРИЦЕЛ      <   "+wstring(aimMode==0?L"ровный":aimMode==1?L"по поверхности, плавно":L"по поверхности, точно")+L"   >":i==5?L"БЕССМЕРТИЕ  <   "+wstring(godMode?L"вкл":L"выкл")+L"   >":wstring(L"НАЗАД")):''')
r(r'fprintf(f,"video %.2f %.2f %.2f\n",bright,gammaV,satV);',r'fprintf(f,"video %.2f %.2f %.2f\n",bright,gammaV,satV);fprintf(f,"aim %d %d\n",aimMode,godMode?1:0);')
r(' if(fscanf(f," video %f %f %f",&b1,&g1,&s1)==3){bright=clamp(b1,.6f,2.f);gammaV=clamp(g1,.6f,2.2f);satV=clamp(s1,0.f,2.f);}',' if(fscanf(f," video %f %f %f",&b1,&g1,&s1)==3){bright=clamp(b1,.6f,2.f);gammaV=clamp(g1,.6f,2.2f);satV=clamp(s1,0.f,2.f);}\n int am,gm;if(fscanf(f," aim %d %d",&am,&gm)==2){aimMode=clamp(am,0,2);godMode=gm;}')
r('focus=4;chooseMenu();if(settingsOpen)return 142;','focus=6;chooseMenu();if(settingsOpen)return 142;')
r('L"0.31",gold','L"0.32",gold');r('К версии 0.31','К версии 0.32');r('BUILD  0.31','BUILD  0.32');r('0.31   /   Mass','0.32   /   Spray')
f.write_text(s,'utf8');print('ok')
