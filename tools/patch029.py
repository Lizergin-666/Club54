# 0.29: red dot cursor, waves end on a full clear, brightness/gamma/saturation settings,
# hero tilts the weapon (and upper body) toward the target.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('float topZoom=1,chaseDist=9;','float aimPitch=0,aimPitchGoal=0,bright=1.15f,gammaV=1.12f,satV=1.05f;bool settingsOpen=false;\nfloat topZoom=1,chaseDist=9;')

# ---- waves: spawn 26 s, then the wave ends only when everyone is down; 2.2 s turn before the next
r('void advanceWave(){wave++;waveAge=0;spawnCD=0;}','void advanceWave(){wave++;waveAge=stage==RIDGE?-2.2f:0.f;spawnCD=0;}')
r(''' if(!akMode()){waveAge+=dt;if(waveAge>=waveDuration)advanceWave();}''',''' if(!akMode()){waveAge+=dt;if(waveAge>=26&&guests.empty())advanceWave();}''')
r(''' if((akMode()||waveAge<26)&&spawnCD<=0''',''' if((akMode()||(waveAge>=0&&waveAge<26))&&spawnCD<=0''')
r('''{int ws=::side();turn=float((!akMode()&&waveAge>=28)?-ws:ws)*90.f;}''','''turn=float(::side())*90.f;''')
r('''(akMode()?wstring(L"    КАЛАШ  БЕЗ ПЕРЕРЫВА"):L"    "+n(int(ceil(waveDuration-waveAge)))+L" с"),akMode()||waveAge>31?pink:gold);''',
  '''(akMode()?wstring(L"    КАЛАШ  БЕЗ ПЕРЕРЫВА"):waveAge<0?wstring(L"    РАЗВОРОТ"):waveAge<26?L"    "+n(int(ceil(26-waveAge)))+L" с":L"    ДОБЕЙ  "+n(guests.size())),akMode()||waveAge>=26?pink:gold);''')
r('''(waveAge>=26?L"Перерыв   ":L"")+wstring(''','''(waveAge>=26&&!akMode()?L"Добей всех   ":L"")+wstring(''')
r('''rect(mid-201,113,402*waveAge/waveDuration,3,pink);''','''rect(mid-201,113,402*sat(waveAge/26),3,pink);''')

# ---- red dot cursor with a soft glow (top view)
r('''void rect(float x,float y,float w,float h,int c,float a=1){''','''void rect(float x,float y,float w,float h,int c,float a=1);
void redDot(float x,float y){
 auto p=rgb(0xff2436);glBegin(GL_TRIANGLE_FAN);glColor4f(p.x,p.y,p.z,.42f);glVertex2f(x,y);glColor4f(p.x,p.y,p.z,0);
 for(int i=0;i<=24;i++)glVertex2f(x+11*cosf(i*pi/12),y+11*sinf(i*pi/12));glEnd();
 glBegin(GL_TRIANGLE_FAN);glColor4f(1,.35f,.4f,1);glVertex2f(x,y);glColor4f(p.x,p.y,p.z,.95f);
 for(int i=0;i<=16;i++)glVertex2f(x+3.2f*cosf(i*pi/8),y+3.2f*sinf(i*pi/8));glEnd();}
void rect(float x,float y,float w,float h,int c,float a){''')
r('''if(!fpsView){rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);}else if(camMode==2)''','''if(!fpsView)redDot(x,y);else if(camMode==2)''')
r(''' else if(!turning&&!overDial(x,y)&&!drawer){rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);}''',''' else if(!turning&&!overDial(x,y)&&!drawer)redDot(x,y);''')

# ---- weapon pitch: smooth toward the target's elevation
r(''' V delta=target-hand;aim=atan2f(delta.y,delta.x);''',''' V delta=target-hand;aim=atan2f(delta.y,delta.x);
 aimPitchGoal=clamp(atan2f(delta.z,max(.3f,V{delta.x,delta.y}.len())),-.85f,.75f);''')
r(''' advanceFX(dt);dashCD-=dt;fireCD-=dt;inv-=dt;cleanCD-=dt;''',''' advanceFX(dt);dashCD-=dt;fireCD-=dt;inv-=dt;cleanCD-=dt;
 aimPitch+=(aimPitchGoal-aimPitch)*(1-expf(-dt*12));''')
# upper body of the posed hero mesh turns about the shoulders
r(''' static bool resting=false;
 if(resting&&travel.len()<.0001f)return {};
 resting=travel.len()<.0001f;''',''' static bool resting=false;static float lastPitch=0;
 if(resting&&travel.len()<.0001f&&fabsf(aimPitch-lastPitch)<.004f)return {};
 resting=travel.len()<.0001f;lastPitch=aimPitch;''')
r(''' BindBuffer(GL_ARRAY_BUFFER,djVB);BufferData(GL_ARRAY_BUFFER,posed.size()*2,posed.data(),GL_STREAM_DRAW);
 return bob;''',''' {// Aim up or down: chest, arms and head bend about the shoulder line.
 V piv=(a[3]+a[4])*.5f;float c=cosf(aimPitch),sn=sinf(aimPitch);
 for(int i=0;i<d.nv;i++){short* src=&neutral[i*10];float z=src[2]*.0001f;
 float hw=sat((z-1.f)/.32f);if(hw<=0)continue;
 // Arms (forward of the chest) take the full angle, chest and head a third of it.
 V q0{src[0]*.0001f,src[1]*.0001f,z};float head=sat(1.f-(q0-a[2]).len()/.26f);
 float w=hw*(.32f+.68f*sat((q0.x-piv.x+.02f)/.14f)*(1.f-head));
 float cc=1+(c-1)*w,ss=sn*w,inv=1/sqrtf(cc*cc+ss*ss);cc*=inv;ss*=inv;
 auto dst=&posed[i*10];
 for(int k:{0,3}){float x=src[k]*.0001f,zz=src[k+2]*.0001f;if(!k){x-=piv.x;zz-=piv.z;}
 float nx=x*cc-zz*ss,nz=x*ss+zz*cc;if(!k){nx+=piv.x;nz+=piv.z;}
 dst[k]=short(roundf(nx*10000));dst[k+1]=src[k+1];dst[k+2]=short(roundf(nz*10000));}}}
 BindBuffer(GL_ARRAY_BUFFER,djVB);BufferData(GL_ARRAY_BUFFER,posed.size()*2,posed.data(),GL_STREAM_DRAW);
 return bob;''')
# the gun follows the same pitch
r(''' V hand=point(8);auto& kit=kits[gun];''',''' auto& kit=kits[gun];
 float pc=cosf(aimPitch),ps=sinf(aimPitch);V shoulder=(point(3)+point(4))*.5f,rel=point(8)-shoulder;
 float fwd=dot3(rel,u),hi=dot3(rel,axis);V lat=rel-u*fwd-axis*hi;
 V hand=shoulder+lat+u*(fwd*pc-hi*ps)+axis*(fwd*ps+hi*pc);
 V gu=u*pc+axis*ps,gz=axis*pc-u*ps;''')
a=s.index(''' float wide=gun==3?.145f:gun>=4?.12f:.078f;''')
b=s.index(''' if(showroom){auto t=[](V q)''',a)
seg=s[a:b].replace('u*','gu*').replace('Z*','gz*')
s=s[:a]+seg+s[b:]

# ---- colour grade: full-screen pass after the scene
r('''void render(){invDist=0;''','''GLuint gradeProg=0,gradeTex=0;int gradeW=0,gradeH=0;
void colorGrade(){
 if(fabsf(bright-1)<.005f&&fabsf(gammaV-1)<.005f&&fabsf(satV-1)<.005f)return;
 if(!gradeProg)gradeProg=program(R"(#version 330
 out vec2 uv;void main(){vec2 v=vec2(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1);uv=v*.5+.5;gl_Position=vec4(v,0,1);})",R"(#version 330
 in vec2 uv;out vec4 frag;uniform sampler2D scene;uniform vec4 g;
 void main(){vec3 c=texture(scene,uv).rgb*g.x;float l=dot(c,vec3(.25,.6,.15));c=max(vec3(0),mix(vec3(l),c,g.z));frag=vec4(pow(c,vec3(1./g.y)),1);})");
 if(!gradeTex||gradeW!=width||gradeH!=height){if(!gradeTex)glGenTextures(1,&gradeTex);glBindTexture(GL_TEXTURE_2D,gradeTex);
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,width,height,0,GL_RGBA,GL_UNSIGNED_BYTE,nullptr);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);gradeW=width;gradeH=height;}
 ActiveTexture(GL_TEXTURE0);glBindTexture(GL_TEXTURE_2D,gradeTex);glCopyTexSubImage2D(GL_TEXTURE_2D,0,0,0,0,0,width,height);
 glViewport(0,0,width,height);glDisable(GL_BLEND);glDisable(GL_DEPTH_TEST);glDepthMask(0);
 BindVertexArray(vao);UseProgram(gradeProg);Uniform1i(GetUniformLocation(gradeProg,"scene"),0);Uniform4f(GetUniformLocation(gradeProg,"g"),bright,gammaV,satV,0);
 glDrawArrays(GL_TRIANGLES,0,3);
 BindVertexArray(0);UseProgram(0);glBindTexture(GL_TEXTURE_2D,0);glDepthMask(1);glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);}
void render(){invDist=0;''')
r(''' paint();
 drawSprites();
}''',''' paint();
 drawSprites();
 if(!lab&&!showroom)colorGrade();
}''')

# ---- settings panel in the pause menu
r('int rows(){return stage==MENU?6:2;}','int rows(){return settingsOpen?5:stage==MENU?6:pauseGame?3:2;}')
r('void nudgeSens(int d){','''void nudgeVideo(int row,int d){
 if(row==0)bright=clamp(roundf((bright+.05f*d)*20)/20,.6f,2.f);
 if(row==1)gammaV=clamp(roundf((gammaV+.05f*d)*20)/20,.6f,2.2f);
 if(row==2)satV=clamp(roundf((satV+.05f*d)*20)/20,0.f,2.f);
 if(row==3)mouseSens=clamp(roundf((mouseSens+.25f*d)*4)/4,.25f,3.f);
 saveSettings();}
void nudgeSens(int d){''')
r(''' if(stage==MENU){if(focus==5)quit=true;''',''' if(settingsOpen){if(focus==4){settingsOpen=false;focus=1;}else nudgeVideo(focus,1);return;}
 if(pauseGame&&stage!=MENU&&focus==1){settingsOpen=true;focus=0;return;}
 if(pauseGame&&stage!=MENU&&focus==2){beginMode(MENU);return;}
 if(stage==MENU){if(focus==5)quit=true;''')
r('''txt(70,y+32,stage==MENU?(i==4?''','''txt(70,y+32,settingsOpen?(i==0?L"ЯРКОСТЬ     <   "+n(int(roundf(bright*100)))+L"%   >":i==1?L"ГАММА       <   "+n(int(roundf(gammaV*100)))+L"%   >":i==2?L"ЦВЕТ        <   "+n(int(roundf(satV*100)))+L"%   >":i==3?L"МЫШЬ        <   "+n(int(roundf(mouseSens*100)))+L"%   >":wstring(L"НАЗАД")):stage!=MENU&&pauseGame?(i==0?wstring(L"ПРОДОЛЖИТЬ"):i==1?wstring(L"НАСТРОЙКИ"):wstring(L"В МЕНЮ")):stage==MENU?(i==4?''')
r(''' if(panel()&&stage==MENU&&focus==4&&(k==VK_LEFT||k==VK_RIGHT)){nudgeSens(k==VK_RIGHT?1:-1);return;}''',''' if(panel()&&stage==MENU&&focus==4&&(k==VK_LEFT||k==VK_RIGHT)&&!settingsOpen){nudgeSens(k==VK_RIGHT?1:-1);return;}
 if(panel()&&settingsOpen&&focus<4&&(k==VK_LEFT||k==VK_RIGHT)){nudgeVideo(focus,k==VK_RIGHT?1:-1);return;}
 if(panel()&&settingsOpen&&k==VK_ESCAPE){settingsOpen=false;focus=1;return;}''')
r('''int lk;float hd,el,zm,px,py;''','''int lk;float hd,el,zm,px,py,b1,g1,s1;''')
r(''' fclose(f);}
void saveSettings(){''',''' if(fscanf(f," video %f %f %f",&b1,&g1,&s1)==3){bright=clamp(b1,.6f,2.f);gammaV=clamp(g1,.6f,2.2f);satV=clamp(s1,0.f,2.f);}
 fclose(f);}
void saveSettings(){''')
r(r'''camPan.x,camPan.y);fclose(f);}''',r'''camPan.x,camPan.y);fprintf(f,"video %.2f %.2f %.2f\n",bright,gammaV,satV);fclose(f);}''')

r('L"0.28",gold','L"0.29",gold');r('К версии 0.28','К версии 0.29');r('BUILD  0.28','BUILD  0.29');r('0.28   /   Rig','0.29   /   Clear')
f.write_text(s,'utf8');print('ok')
