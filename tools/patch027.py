# 0.27: top view turns to the wave and zooms out with height, laser sight + hover target,
# slow corpse bleaching, steadier feet on the heap, silhouettes in the 3D cameras,
# mouse sensitivity, no aim marks in the 3D cameras.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)

# --- top camera: face the incoming wave, pull back with height
r('void cameraTick(float dt){','int side();bool akMode();extern float waveAge;\nvoid cameraTick(float dt){')
r(''' smoothAxis(edgeTurn,turnRate,turn,dt,29.f);''',''' // On the hill the view turns so the wave always comes from the top of the screen;
 // in the break it already swings to the next side.
 if(stage==RIDGE&&autoEdge&&!overview){int ws=::side();turn=float((!akMode()&&waveAge>=28)?-ws:ws)*90.f;}
 smoothAxis(edgeTurn,turnRate,turn,dt,stage==RIDGE?75.f:29.f);''')
r(''' cw*=zoom;ch*=zoom;''',''' cw*=zoom;ch*=zoom;
 if(stage==RIDGE){float back=1+.075f*min(max(0.f,trackZ),8.f);cw*=back;ch*=back;}''')
r('autoEdge?L"F8   Поворот у края   ВКЛ":L"F8   Поворот у края   ВЫКЛ"','autoEdge?(stage==RIDGE?L"F8   Поворот к волне   ВКЛ":L"F8   Поворот у края   ВКЛ"):(stage==RIDGE?L"F8   Поворот к волне   ВЫКЛ":L"F8   Поворот у края   ВЫКЛ")')

# --- laser sight and hovered guest (top view)
r('bool hidePile=false,','bool laserOn=false,hoverOn=false;V laserA,laserB,hoverPos;float mouseSens=1;\nbool hidePile=false,')
r(''' if(stage==RIDGE){
 float score=1.65f;
 for(auto& e:guests){V u=e.p+Z*(standing(e)+1);
 V projected=screenPoint(u)-V{(mouseX*2-1)*cw,(mouseY*2-1)*ch};
 if(projected.len()<score){score=projected.len();target.z=u.z;}}
 target=planePoint((mouseX*2-1)*cw,(mouseY*2-1)*ch,target.z);
 }''',''' hoverOn=false;
 if(stage==RIDGE&&!fpsView){
 // The guest under the cursor is a target only with a clear line over the heap.
 float score=1.65f;
 for(auto& e:guests){V u=e.p+Z*(standing(e)+1);
 float off=(screenPoint(u)-V{(mouseX*2-1)*cw,(mouseY*2-1)*ch}).len();if(off>=score)continue;
 V d=u-hand;bool blocked=false;for(float t=.08f;t<.95f&&!blocked;t+=.05f){V q=hand+d*t;blocked=q.z<pathHeight(q)-.1f;}
 if(!blocked){score=off;hoverOn=true;hoverPos=u;}}
 target=hoverOn?hoverPos:planePoint((mouseX*2-1)*cw,(mouseY*2-1)*ch,foot+1.2f);
 }''')
r(''' if(autoFire&&!held&&!fpsView){for(auto& e:guests)''',''' if(autoFire&&!held&&!fpsView&&!hoverOn){for(auto& e:guests)''')
r(''' V delta=target-hand;aim=atan2f(delta.y,delta.x);''',''' V delta=target-hand;aim=atan2f(delta.y,delta.x);
 laserOn=!fpsView&&(stage==RIDGE||stage==FIGHT);
 if(laserOn){
 // Thin red beam: ends on the target, or where the heap would stop the shot.
 V u=delta.unit();float reach=hoverOn?delta.len():28.f,t=.3f;
 for(;t<reach;t+=.12f){V q=hand+u*t;if(q.z<pathHeight(q)-.05f)break;}
 laserA=hand+u*.35f;laserB=hand+u*min(t,reach);}''')
r(''' if(!lab&&!(fpsView&&camMode==2))person(hero+Z*foot,aim,10,''',''' if(laserOn&&!fpsView&&playView&&stage!=BENCH){
 glowLine(laserA,laserB,.05f,0xff2a3a,.75f);spot(laserB,.22f,0xff3040,.95f);
 if(hoverOn){spot(hoverPos-Z*(1-.03f),.62f,0xff3b4a,.95f);spot(hoverPos+Z*.1f,.55f,0xff3b4a,.32f);}}
 if(!lab&&!(fpsView&&camMode==2))person(hero+Z*foot,aim,10,''')

# --- corpses bleach slowly, and less
r(''' float t=sat((clockT-r.settledAt-.2f)/1.65f);''',''' float t=sat((clockT-r.settledAt-.4f)/2.3f);''')
r(''' float strength=quiet==2?1.f:min(.92f,.38f+.38f*density+.16f*distanceLOD);''',''' float strength=quiet==2?1.f:min(.78f,.3f+.34f*density+.14f*distanceLOD);''')

# --- feet: keep up with the slope, smoother support
r(''' float desired=clamp(d*10.f,-3.9f,1.82f);
 velocity+=clamp(desired-velocity,-dt*16.f,dt*12.f);''',''' // Rising is fast so feet never sink into the heap; falling stays soft.
 float desired=clamp(d*14.f,-3.9f,6.5f);
 velocity+=clamp(desired-velocity,-dt*30.f,dt*45.f);''')
r('''float floorGoal(V p,V d,float z){
 float here=pathHeight(p);
 float ahead=pathHeight(p+d*.48f);''','''float smoothHeight(V p){
 // Averages the support envelope over 30 cm so bodies do not read as stair steps.
 float c=pathHeight(p),a=(pathHeight(p+V{.15f,.15f})+pathHeight(p+V{-.15f,.15f})+pathHeight(p+V{.15f,-.15f})+pathHeight(p+V{-.15f,-.15f}))*.25f;
 return max(c-.08f,.45f*c+.55f*a);}
float floorGoal(V p,V d,float z){
 float here=smoothHeight(p);
 float ahead=smoothHeight(p+d*.48f);''')

# --- silhouettes in the 3D cameras: dark edge + cool rim on living people
r('flat in float mode;out vec4 frag;\nvoid main(){\n if(revealDJ!=0){','flat in float mode;out vec4 frag;uniform vec4 eyeW;\nvoid main(){\n if(revealDJ!=0){')
r(''' albedo*=mix(.56,1.,s)*(.97+.08*cone(world));if(sun.z>.5)albedo+=vec3(.035,.048,.066)*s;}''',''' albedo*=mix(.56,1.,s)*(.97+.08*cone(world));if(sun.z>.5)albedo+=vec3(.035,.048,.066)*s;}
 if(eyeW.w>.5&&actor!=0&&mode==0.){
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));float g=1.-abs(dot(n,normalize(eyeW.xyz-world)));
 if(actor==2)albedo*=1.-.42*smoothstep(.55,.97,g);
 else{albedo+=vec3(.16,.22,.30)*smoothstep(.45,.82,g)*(1.-smoothstep(.86,.98,g));albedo*=1.-.6*smoothstep(.86,.98,g);}}''')
r('Uniform1i(GetUniformLocation(p,"reliefOn"),relief&&playView);','Uniform1i(GetUniformLocation(p,"reliefOn"),relief&&playView&&!(fpsView&&p==modelP));Uniform4f(GetUniformLocation(p,"eyeW"),eyePos.x,eyePos.y,eyePos.z,fpsView?1.f:0.f);')

# --- no aim marks or cursor in the 3D cameras (first person keeps a small dot)
r(''' float x=mouseX*w,y=mouseY*h;aimMark(x,y,w,h);rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);return;}''',''' float x=mouseX*w,y=mouseY*h;if(!fpsView){rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);}else if(camMode==2)rect(w*.5f-1,h*.5f-1,3,3,ivory);return;}''')
r(''' float x=mouseX*w,y=mouseY*h;aimMark(x,y,w,h);
 if(!turning&&!overDial(x,y)&&!drawer){rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);}''',''' float x=mouseX*w,y=mouseY*h;
 if(fpsView){if(camMode==2)rect(w*.5f-1,h*.5f-1,3,3,ivory);}
 else if(!turning&&!overDial(x,y)&&!drawer){rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);}''')

# --- mouse sensitivity (main menu, saved next to the game)
r('lookYaw+=(px-cx)*.0024f;lookPitch=clamp(lookPitch-(py-cy)*.0024f,','lookYaw+=(px-cx)*.0024f*mouseSens;lookPitch=clamp(lookPitch-(py-cy)*.0024f*mouseSens,')
r('int rows(){return stage==MENU?5:2;}','''int rows(){return stage==MENU?6:2;}
wstring settingsPath(){wchar_t p[MAX_PATH];GetModuleFileNameW(nullptr,p,MAX_PATH);wstring d(p);return d.substr(0,d.find_last_of(L"\\\\")+1)+L"settings.cfg";}
void loadSettings(){FILE* f=_wfopen(settingsPath().c_str(),L"r");if(!f)return;float v;if(fscanf(f,"mouse %f",&v)==1)mouseSens=clamp(v,.25f,3.f);fclose(f);}
void saveSettings(){if(testing)return;FILE* f=_wfopen(settingsPath().c_str(),L"w");if(!f)return;fprintf(f,"mouse %.2f\\n",mouseSens);fclose(f);}
void nudgeSens(int d){mouseSens=clamp(roundf((mouseSens+.25f*d)*4)/4,.25f,3.f);saveSettings();}''')
r(''' if(stage==MENU){if(focus==4)quit=true;else beginMode(''',''' if(stage==MENU){if(focus==5)quit=true;else if(focus==4){mouseSens=mouseSens>=2.99f?.25f:mouseSens+.25f;saveSettings();}else beginMode(''')
r('''L"04     ТЕСТ ГРАФИКИ   /   30 с",L"05     ВЫХОД"};''','''L"04     ТЕСТ ГРАФИКИ   /   30 с",L"",L"06     ВЫХОД"};''')
r('''txt(70,y+32,stage==MENU?labels[i]:i?''','''txt(70,y+32,stage==MENU?(i==4?L"05     МЫШЬ   <   "+n(int(roundf(mouseSens*100)))+L"%   >":wstring(labels[i])):i?''')
r(''' if(panel()){if(k==VK_UP||k==VK_DOWN)''',''' if(panel()&&stage==MENU&&focus==4&&(k==VK_LEFT||k==VK_RIGHT)){nudgeSens(k==VK_RIGHT?1:-1);return;}
 if(panel()){if(k==VK_UP||k==VK_DOWN)''')

r('L"0.26",gold','L"0.27",gold');r('К версии 0.26','К версии 0.27');r('BUILD  0.26','BUILD  0.27');r('0.26   /   Kalash','0.27   /   Sight')
f.write_text(s,'utf8');print('ok')
