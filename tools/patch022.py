# 0.22 Viewpoint: over-the-shoulder and first-person cameras (F7), hide HUD (F6).
# Run once from the repo root: py -3 tools/patch022.py
from pathlib import Path
f = Path('source/club.cpp')
s = f.read_text('utf8')

def r(a, b, count=1):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b, count)

# Versions
r('L"0.21",gold', 'L"0.22",gold')
r('К версии 0.21', 'К версии 0.22')
r('BUILD  0.21', 'BUILD  0.22')
r('0.21   /   Momentum', '0.22   /   Viewpoint')

# GL entry point for matrices
r('A(PFNGLUNIFORM1IPROC,Uniform1i)', 'A(PFNGLUNIFORM1IPROC,Uniform1i) A(PFNGLUNIFORMMATRIX4FVPROC,UniformMatrix4fv)')

# Camera state and matrix helpers. The club world is mirrored relative to a
# right-handed camera (top view: +X right, +Y toward the viewer), so the side
# axis is Z x forward to keep the same handedness as the top view.
r('V glide;float invDist=0,focusDepth=0,sizeLift=0;', '''V glide;float invDist=0,focusDepth=0,sizeLift=0;
// Camera modes: 0 top (classic), 1 over the shoulder, 2 first person.
int camMode=0;float lookYaw=0,lookPitch=-.1f;bool fpsView=false,hudOff=false;
float VP[16],IVP[16];V eyePos,eyeDir{1,0,0};
void mulMat(const float*a,const float*b,float*o){for(int c=0;c<4;c++)for(int w=0;w<4;w++){float t=0;for(int k=0;k<4;k++)t+=a[k*4+w]*b[c*4+k];o[c*4+w]=t;}}
void invMat(const float*m,float*o){
 float v[16];
 v[0]=m[5]*m[10]*m[15]-m[5]*m[11]*m[14]-m[9]*m[6]*m[15]+m[9]*m[7]*m[14]+m[13]*m[6]*m[11]-m[13]*m[7]*m[10];
 v[4]=-m[4]*m[10]*m[15]+m[4]*m[11]*m[14]+m[8]*m[6]*m[15]-m[8]*m[7]*m[14]-m[12]*m[6]*m[11]+m[12]*m[7]*m[10];
 v[8]=m[4]*m[9]*m[15]-m[4]*m[11]*m[13]-m[8]*m[5]*m[15]+m[8]*m[7]*m[13]+m[12]*m[5]*m[11]-m[12]*m[7]*m[9];
 v[12]=-m[4]*m[9]*m[14]+m[4]*m[10]*m[13]+m[8]*m[5]*m[14]-m[8]*m[6]*m[13]-m[12]*m[5]*m[10]+m[12]*m[6]*m[9];
 v[1]=-m[1]*m[10]*m[15]+m[1]*m[11]*m[14]+m[9]*m[2]*m[15]-m[9]*m[3]*m[14]-m[13]*m[2]*m[11]+m[13]*m[3]*m[10];
 v[5]=m[0]*m[10]*m[15]-m[0]*m[11]*m[14]-m[8]*m[2]*m[15]+m[8]*m[3]*m[14]+m[12]*m[2]*m[11]-m[12]*m[3]*m[10];
 v[9]=-m[0]*m[9]*m[15]+m[0]*m[11]*m[13]+m[8]*m[1]*m[15]-m[8]*m[3]*m[13]-m[12]*m[1]*m[11]+m[12]*m[3]*m[9];
 v[13]=m[0]*m[9]*m[14]-m[0]*m[10]*m[13]-m[8]*m[1]*m[14]+m[8]*m[2]*m[13]+m[12]*m[1]*m[10]-m[12]*m[2]*m[9];
 v[2]=m[1]*m[6]*m[15]-m[1]*m[7]*m[14]-m[5]*m[2]*m[15]+m[5]*m[3]*m[14]+m[13]*m[2]*m[7]-m[13]*m[3]*m[6];
 v[6]=-m[0]*m[6]*m[15]+m[0]*m[7]*m[14]+m[4]*m[2]*m[15]-m[4]*m[3]*m[14]-m[12]*m[2]*m[7]+m[12]*m[3]*m[6];
 v[10]=m[0]*m[5]*m[15]-m[0]*m[7]*m[13]-m[4]*m[1]*m[15]+m[4]*m[3]*m[13]+m[12]*m[1]*m[7]-m[12]*m[3]*m[5];
 v[14]=-m[0]*m[5]*m[14]+m[0]*m[6]*m[13]+m[4]*m[1]*m[14]-m[4]*m[2]*m[13]-m[12]*m[1]*m[6]+m[12]*m[2]*m[5];
 v[3]=-m[1]*m[6]*m[11]+m[1]*m[7]*m[10]+m[5]*m[2]*m[11]-m[5]*m[3]*m[10]-m[9]*m[2]*m[7]+m[9]*m[3]*m[6];
 v[7]=m[0]*m[6]*m[11]-m[0]*m[7]*m[10]-m[4]*m[2]*m[11]+m[4]*m[3]*m[10]+m[8]*m[2]*m[7]-m[8]*m[3]*m[6];
 v[11]=-m[0]*m[5]*m[11]+m[0]*m[7]*m[9]+m[4]*m[1]*m[11]-m[4]*m[3]*m[9]-m[8]*m[1]*m[7]+m[8]*m[3]*m[5];
 v[15]=m[0]*m[5]*m[10]-m[0]*m[6]*m[9]-m[4]*m[1]*m[10]+m[4]*m[2]*m[9]+m[8]*m[1]*m[6]-m[8]*m[2]*m[5];
 float det=m[0]*v[0]+m[1]*v[4]+m[2]*v[8]+m[3]*v[12];det=abs(det)<1e-12f?0:1/det;
 for(int i=0;i<16;i++)o[i]=v[i]*det;}
void clipOf(V p,float c[4]){for(int w=0;w<4;w++)c[w]=VP[w]*p.x+VP[4+w]*p.y+VP[8+w]*p.z+VP[12+w];}
void buildView(V eye,V look,float fov,float aspect){
 V f=look.unit(),side=cross(Z,f).unit(),up=cross(f,side);
 auto d=[](V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;};
 float view[16]={side.x,up.x,-f.x,0, side.y,up.y,-f.y,0, side.z,up.z,-f.z,0, -d(side,eye),-d(up,eye),d(f,eye),1};
 float nr=.05f,fr=240,t=1/tanf(fov*pi/360);
 float proj[16]={t/aspect,0,0,0, 0,t,0,0, 0,0,(fr+nr)/(nr-fr),-1, 0,0,2*fr*nr/(nr-fr),0};
 mulMat(proj,view,VP);invMat(VP,IVP);eyePos=eye;eyeDir=f;}''')

# CPU projection helpers follow the active camera.
r('V screenPoint(V v){V p=localXY(v);', 'V screenPoint(V v){if(fpsView){float c[4];clipOf(v,c);if(c[3]<.05f)return {1e4f,1e4f};return {c[0]/c[3]*cw,-c[1]/c[3]*ch};}\n V p=localXY(v);')
r('V planePoint(float x,float y,float z){', '''V planePoint(float x,float y,float z){
 if(fpsView){float a[4],b[4],nx=x/cw,ny=-y/ch;
 for(int w=0;w<4;w++){a[w]=IVP[w]*nx+IVP[4+w]*ny-IVP[8+w]+IVP[12+w];b[w]=IVP[w]*nx+IVP[4+w]*ny+IVP[8+w]+IVP[12+w];}
 V n0={a[0]/a[3],a[1]/a[3],a[2]/a[3]},f0={b[0]/b[3],b[1]/b[3],b[2]/b[3]};
 float t=abs(n0.z-f0.z)<1e-5f?60.f:(n0.z-z)/(n0.z-f0.z);if(t<0)t=60;return n0+(f0-n0)*min(t,1.f);}''')
r('bool visible(V p,float pad=2){', 'bool visible(V p,float pad=2){if(fpsView){float c[4];clipOf(p,c);return c[3]>-pad&&abs(c[0])<c[3]*1.15f+pad*2.5f&&abs(c[1])<c[3]*1.15f+pad*2.5f;}')

# Model shader: real perspective when a new camera is active.
r('uniform int deep;layout(location=9)in vec3 fit;flat out float paintMark;', 'uniform mat4 vp;uniform int fp;uniform int deep;layout(location=9)in vec3 fit;flat out float paintMark;')
r(' gl_Position=vec4((q-vec2(0.,w.z*orbit.z)-view.xy)/view.zw,-dep/300.,1.-lensA.x*dep);',
  ' gl_Position=vec4((q-vec2(0.,w.z*orbit.z)-view.xy)/view.zw,-dep/300.,1.-lensA.x*dep);\n if(fp!=0)gl_Position=vp*vec4(w,1.);')

# Floor: one full-screen pass. Under a perspective camera cast a ray to z=0.
r('in vec2 uv;out vec4 frag;uniform vec4 lensA,lensB;uniform vec4 orbit;uniform vec4 view,clk;uniform int deep;uniform sampler2D armor',
  'uniform mat4 ivp;uniform int fp;in vec2 uv;out vec4 frag;uniform vec4 lensA,lensB;uniform vec4 orbit;uniform vec4 view,clk;uniform int deep;uniform sampler2D armor')
r(' vec2 p=mat2(orbit.x,orbit.y,-orbit.y,orbit.x)*(view.xy+uv*view.zw/max(.03,pw));float t=clk.x;',
  ''' vec2 p=mat2(orbit.x,orbit.y,-orbit.y,orbit.x)*(view.xy+uv*view.zw/max(.03,pw));float t=clk.x;
 if(fp!=0){vec4 n0=ivp*vec4(uv,-1.,1.),f0=ivp*vec4(uv,1.,1.);n0/=n0.w;f0/=f0.w;
 if(n0.z<=f0.z+1e-5){frag=vec4(.016,.011,.028,1.);return;}
 p=mix(n0.xy,f0.xy,n0.z/(n0.z-f0.z));
 if(max(abs(p.x)-38.,abs(p.y)-30.)>0.){frag=vec4(.016,.011,.028,1.);return;}}''')

# Uniforms, and screen-space passes that assume the top projection stay off.
r(' bool enabled=playView&&!classic;', ' bool enabled=playView&&!classic&&!fpsView;\n Uniform1i(GetUniformLocation(p,"fp"),fpsView);\n UniformMatrix4fv(GetUniformLocation(p,p==floorP?"ivp":"vp"),1,GL_FALSE,p==floorP?IVP:VP);')
r(' if(k==4)peoplePass(true);if(k==4&&(lights&2))ambient();', ' if(k==4)peoplePass(true);if(k==4&&(lights&2)&&!fpsView)ambient();')
r(' if(!playView||classic||lens.blur<.005f||overview)return;', ' if(!playView||classic||lens.blur<.005f||overview||fpsView)return;')

# Render: build the camera, hide the DJ in first person, add a weapon.
r(' if(!lab)decor();\n updateSurface();', ''' fpsView=camMode>0&&playView&&!overview&&(runMode()||stage==CLUB);
 if(fpsView){
 invDist=0;
 V look={cosf(lookPitch)*cosf(lookYaw),cosf(lookPitch)*sinf(lookYaw),sinf(lookPitch)};
 V flat=dir(lookYaw),right={-sinf(lookYaw),cosf(lookYaw),0};
 V eye=camMode==2?hero+Z*(foot+2.05f)+flat*.22f:hero+Z*(foot+1.95f)-look*4.4f+right*1.1f+Z*.35f;
 eye.z=max(eye.z,pathHeight(eye)+.6f);
 buildView(eye,look,camMode==2?80.f:68.f,float(width)/height);
 V h=localXY(hero);cam={h.x,h.y};cw=ch=30;
 }
 if(!lab)decor();
 updateSurface();''')
r(' if(!lab)person(hero+Z*foot,aim,10,', ' if(!lab&&!(fpsView&&camMode==2))person(hero+Z*foot,aim,10,')
r(' if(stage!=MENU&&!lab)crown(hero+Z*foot);', ''' if(stage!=MENU&&!lab&&!(fpsView&&camMode==2))crown(hero+Z*foot);
 if(fpsView&&camMode==2){
 V r={-sinf(lookYaw),cosf(lookYaw),0},u=cross(eyeDir,r).unit();if(u.z<0)u=u*-1;
 float kick=sat(1-fireCD*6);V g=eyePos+eyeDir*(.62f-.05f*(1-kick))+r*.26f-u*.24f;
 add(1,g,eyeDir*.34f,r*.045f,u*.06f,0x242231,2);
 add(1,g-eyeDir*.16f-u*.11f,eyeDir*.06f,r*.04f,u*.11f,0x1a1824,2);
 add(1,g+eyeDir*.3f+u*.065f,eyeDir*.05f,r*.012f,u*.012f,kits[gun].color,1);}''')

# Movement relative to the look direction.
r('V walk(){return worldXY(', 'V walk(){if(fpsView){V f=dir(lookYaw),r={-sinf(lookYaw),cosf(lookYaw),0};return (r*float(keys[\'D\']-keys[\'A\'])+f*float(keys[\'W\']-keys[\'S\'])).unit();}\n return worldXY(')

# Aim along the camera ray: first guest under the crosshair, else the floor or a pile.
r(' if(autoFire&&!held){for(auto& e:guests)', ''' if(fpsView){
 float hit=45;
 for(float t=.5f;t<45;t+=.35f){V q=eyePos+eyeDir*t;if(q.z<pathHeight(q)){hit=t;break;}}
 for(auto& e:guests){V c=e.p+Z*(standing(e)+1);V d=c-eyePos;float t=d.x*eyeDir.x+d.y*eyeDir.y+d.z*eyeDir.z;
 if(t>.3f&&t<hit&&(d-eyeDir*t).len()<.8f)hit=t;}
 target=eyePos+eyeDir*hit;}
 if(autoFire&&!held){for(auto& e:guests)''')

# Keys: F6 hides the HUD, F7 cycles cameras, edge turn moves to F8.
r(' if(k==VK_F6){autoEdge=!autoEdge;return;}', ''' if(k==VK_F6){hudOff=!hudOff;return;}
 if(k==VK_F8){autoEdge=!autoEdge;return;}
 if(k==VK_F7&&!panel()&&!lab&&!showroom&&(runMode()||stage==CLUB)){
 if(camMode==0){lookYaw=aim;lookPitch=-.12f;}
 camMode=(camMode+1)%3;overview=false;
 if(camMode){POINT c={width/2,height/2};ClientToScreen(win,&c);SetCursorPos(c.x,c.y);mouseX=mouseY=.5f;}
 return;}''')
r('txt(w-332,139,autoEdge?L"F6   Поворот у края   ВКЛ":L"F6   Поворот у края   ВЫКЛ"', 'txt(w-332,139,autoEdge?L"F8   Поворот у края   ВКЛ":L"F8   Поворот у края   ВЫКЛ"')

# Mouse look: re-centre the cursor every move.
r(' mouseX=px/float(width);mouseY=py/float(height);\n if(turning){', ''' mouseX=px/float(width);mouseY=py/float(height);
 if(fpsView&&!turning&&!panel()&&!choosing&&!drawer&&GetForegroundWindow()==w){
 int cx=width/2,cy=height/2;
 if(px!=cx||py!=cy){lookYaw+=(px-cx)*.0024f;lookPitch=clamp(lookPitch-(py-cy)*.0024f,-1.3f,1.f);
 POINT c={cx,cy};ClientToScreen(w,&c);SetCursorPos(c.x,c.y);}
 mouseX=mouseY=.5f;if(m==WM_LBUTTONDOWN)held=true;return 0;}
 if(turning){''')

# HUD: F6 leaves only the crosshair and pickup icons.
r('void hud(){', 'bool panel();\nvoid hud(){')
r(' if(choosing){showChoice(w,h);return;}', ''' if(choosing){showChoice(w,h);return;}
 if(hudOff&&!panel()&&!showroom&&stage!=BENCH){
 if(runMode())lootLabels(w,h);
 float x=mouseX*w,y=mouseY*h;rect(x-10,y,21,1,cyan);rect(x,y-10,1,21,cyan);return;}''')
r(' if(canOrbit())drawDial(w,h);', ' if(canOrbit()&&!fpsView)drawDial(w,h);')
r('L"    Tab   Обзор    Esc   Пауза"', 'L"    Tab   Обзор    F7   Камера    F6   Скрыть всё    Esc   Пауза"')
r('rect(18,h-64,min(990.f,w-36),48,ink,.84);', 'rect(18,h-64,min(1290.f,w-36),48,ink,.84);')

f.write_text(s, 'utf8')
print('patched', len(s))
