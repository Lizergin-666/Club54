# 0.28: camera rig in the top view: wheel zoom, pan arrows and a lock button on the globe;
# the locked view follows the wave and swings 180 degrees in about 2 s.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('bool laserOn=false,','float topZoom=1,chaseDist=9;V camPan;bool camLocked=false;\nbool laserOn=false,')
# Zoom and pan in the top view.
r(''' if(stage==RIDGE){float back=1+.075f*min(max(0.f,trackZ),8.f);cw*=back;ch*=back;}''',''' if(stage==RIDGE){float back=1+.075f*min(max(0.f,trackZ),8.f);cw*=back;ch*=back;}
 cw*=topZoom;ch*=topZoom;''')
r(''' cam={h.x,h.y-slope*(1.09f+z)-(softCamera?lift:0.f)};''',''' cam={h.x+camPan.x,h.y-slope*(1.09f+z)-(softCamera?lift:0.f)+camPan.y};''')
# Chase distance on the wheel too.
r(''' V target=hero+Z*(foot+1.7f);float dist=9.f;''',''' V target=hero+Z*(foot+1.7f);float dist=chaseDist;''')
# 180 degrees in about two seconds.
r('smoothAxis(edgeTurn,turnRate,turn,dt,stage==RIDGE?75.f:29.f);','smoothAxis(edgeTurn,turnRate,turn,dt,stage==RIDGE?140.f:29.f);')
r(''' if(stage==RIDGE&&autoEdge&&!overview)''',''' if(stage==RIDGE&&(autoEdge||camLocked)&&!overview)''')
# Wheel: zoom in every camera that has a distance; weapons stay on 1-6 and the numpad.
r(''' case WM_MOUSEWHEEL:if(camMode==4&&fpsView){camDist=clamp(camDist*(GET_WHEEL_DELTA_WPARAM(k)>0?.86f:1.16f),1.8f,14.f);return 0;}''',''' case WM_MOUSEWHEEL:{bool in=GET_WHEEL_DELTA_WPARAM(k)>0;
 if(camMode==4&&fpsView){camDist=clamp(camDist*(in?.86f:1.16f),1.8f,14.f);return 0;}
 if(camMode==3&&fpsView){chaseDist=clamp(chaseDist*(in?.88f:1.14f),3.f,20.f);return 0;}
 if(!fpsView&&playView&&!overview&&!camLocked&&!panel()&&!choosing){topZoom=clamp(topZoom*(in?.9f:1.11f),.5f,2.3f);return 0;}}''')
r(''' if(k>='1'&&k<='6'){selectKit(k-'1');return;}''',''' if(k>='1'&&k<='6'){selectKit(k-'1');return;}
 if(k>=VK_NUMPAD1&&k<=VK_NUMPAD6){selectKit(k-VK_NUMPAD1);return;}''')
r(''' if(k==VK_HOME&&canOrbit()){edgeTurn=turnRate=0;stopDrag();glide={};heading=0;elevation=defaultTilt;return;}''',''' if(k==VK_HOME&&canOrbit()){if(camLocked)return;edgeTurn=turnRate=0;stopDrag();glide={};heading=0;elevation=defaultTilt;topZoom=1;camPan={};return;}''')
# Globe drag does nothing while locked.
r(''' if(m==WM_LBUTTONDOWN&&overDial(px/sz,py/sz)){
 held=false;''',''' if(m==WM_LBUTTONDOWN&&camButtons(px/sz,py/sz)){held=false;return 0;}
 if(m==WM_LBUTTONDOWN&&overDial(px/sz,py/sz)){
 held=false;if(camLocked)return 0;''')
# Buttons next to the globe.
r('''bool overDial(float x,float y){''','''// Pan arrows and the lock button sit in a panel left of the globe.
struct CamButton{float x,y,w,h;int id;};
vector<CamButton> camLayout(){float w=width/sz,h=height/sz,cx=w-106-169,y=h-296;
 return {{cx-18,y-48,36,26,0},{cx-18,y+10,36,26,1},{cx-63,y-19,36,26,2},{cx+27,y-19,36,26,3},{cx-75,y+48,150,32,4}};}
void saveSettings();
bool camButtons(float x,float y){
 if(!canOrbit()||fpsView)return false;
 for(auto& b:camLayout())if(x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h){
 if(b.id==4)camLocked=!camLocked;
 else if(!camLocked){V d=b.id==0?V{0,-1}:b.id==1?V{0,1}:b.id==2?V{-1,0}:V{1,0};camPan=camPan+d*.8f;camPan.x=clamp(camPan.x,-10.f,10.f);camPan.y=clamp(camPan.y,-10.f,10.f);}
 saveSettings();return true;}
 return false;}
bool overCam(float x,float y){float w=width/sz,h=height/sz;return canOrbit()&&!fpsView&&x>w-106-251&&x<w-106-87&&y>h-296-70&&y<h-296+96;}
bool overDial(float x,float y){''')
r(''' txt(x-68,y+85,L"Наклон   "+dec(elevation),ivory,3);
 if(hot){rect(x-321,y-24,232,56,ink,.95);txt(x-309,y-3,L"ЛКМ   Тяни для поворота",ivory,3);
 txt(x-309,y+20,L"Home   Исходный вид",gold,3);}''',''' txt(x-68,y+85,L"Наклон   "+dec(elevation),ivory,3);
 // Pan arrows, zoom readout and the lock.
 {float bx=x-251;bool over=overCam(mouseX*w,mouseY*h);rect(bx,y-70,164,166,ink,over?.96f:.81f);
 txt(bx+14,y-51,camLocked?L"ВИД ЗАКРЕПЛЁН":L"СДВИГ",camLocked?gold:cyan,3);
 const wchar_t* marks[]={L"^",L"v",L"<",L">"};
 auto list=camLayout();
 for(auto& b:list){bool on=mouseX*w>=b.x&&mouseX*w<b.x+b.w&&mouseY*h>=b.y&&mouseY*h<b.y+b.h;
 if(b.id<4){rect(b.x,b.y,b.w,b.h,camLocked?0x2a2638:on?gold:0x1d3a52);txt(b.x+13,b.y+19,marks[b.id],camLocked?0x6a6680:on?ink:ivory,3);}
 else{rect(b.x,b.y,b.w,b.h,camLocked?gold:on?cyan:0x1d3a52);txt(b.x+12,b.y+22,camLocked?L"ОТКРЕПИТЬ":L"ЗАФИКСИРОВАТЬ",camLocked||on?ink:ivory,3);}}
 txt(bx+14,y+38,L"Колесо  "+n(int(roundf(100/topZoom)))+L"%",ivory,3);}
 if(hot){rect(x-321,y-150,232,56,ink,.95);txt(x-309,y-129,camLocked?L"Вид закреплён":L"ЛКМ   Тяни для поворота",ivory,3);
 txt(x-309,y-106,camLocked?L"Нажми «Открепить»":L"Home   Исходный вид",gold,3);}''')
# Settings file: the camera rig too.
r('''if(fscanf(f,"mouse %f",&v)==1)mouseSens=clamp(v,.25f,3.f);fclose(f);}''','''if(fscanf(f,"mouse %f",&v)==1)mouseSens=clamp(v,.25f,3.f);
 int lk;float hd,el,zm,px,py;if(fscanf(f," cam %d %f %f %f %f %f",&lk,&hd,&el,&zm,&px,&py)==6){camLocked=lk;heading=hd;elevation=clamp(el,25.f,88.f);topZoom=clamp(zm,.5f,2.3f);camPan={clamp(px,-10.f,10.f),clamp(py,-10.f,10.f)};}
 fclose(f);}''')
r(r'''fprintf(f,"mouse %.2f\n",mouseSens);fclose(f);}''',r'''fprintf(f,"mouse %.2f\n",mouseSens);fprintf(f,"cam %d %.2f %.2f %.3f %.2f %.2f\n",camLocked?1:0,heading,elevation,topZoom,camPan.x,camPan.y);fclose(f);}''')
# Unlocking keeps the view; dragging ends by saving it.
r('void stopDrag(){turning=false;if(GetCapture()==win)ReleaseCapture();}','void stopDrag(){if(turning)saveSettings();turning=false;if(GetCapture()==win)ReleaseCapture();}')
r('L"0.27",gold','L"0.28",gold');r('К версии 0.27','К версии 0.28');r('BUILD  0.27','BUILD  0.28');r('0.27   /   Sight','0.28   /   Rig')
f.write_text(s,'utf8');print('ok')
