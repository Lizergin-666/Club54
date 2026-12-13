# 0.23 Impact: Unity Labs CC0 explosion flipbooks, muzzle flashes, glowing tracers and sparks.
from pathlib import Path
f = Path('source/club.cpp')
s = f.read_text('utf8')
def r(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b, 1)

r('struct Nova{V p;float age,radius;int color;};', '''struct Nova{V p;float age,radius;int color;};
// Flipbook explosions (assets/fx, Unity Labs CC0, 5x5 frames) and muzzle flashes.
struct Boom{V p;float age,life,size,spin;int sheet;bool flash;};vector<Boom> booms;
GLuint fxTex[2]={},glowTex=0;float projT=1;''')

r('float VP[16],IVP[16];V eyePos,eyeDir{1,0,0};', 'float VP[16],IVP[16],projScale=1;V eyePos,eyeDir{1,0,0};')
r(' mulMat(proj,view,VP);invMat(VP,IVP);eyePos=eye;eyeDir=f;}', ' mulMat(proj,view,VP);invMat(VP,IVP);eyePos=eye;eyeDir=f;projScale=t;}')

r('void clearFX(){drops.clear();', 'void clearFX(){booms.clear();drops.clear();')
r(' flash=max(0.f,flash-dt);\n', ''' flash=max(0.f,flash-dt);
 for(int i=int(booms.size())-1;i>=0;i--){auto& b=booms[i];b.age+=dt;b.p.z+=dt*(b.flash?0:.55f);if(b.age>=b.life){b=booms.back();booms.pop_back();}}
''')
r(' if(novas.size()<16)novas.push_back({b.p,0,radius,b.color});', ''' if(novas.size()<16)novas.push_back({b.p,0,radius,b.color});
 if(booms.size()<40){booms.push_back({b.p+Z*.5f,0,b.id==3?1.15f:.9f,radius*(b.id==3?.78f:.66f),rnd(0,6.28f),int(rng()%2),false});
 booms.push_back({b.p+Z*.6f,0,.12f,radius*.55f,rnd(0,6.28f),1,true});}''')
r(' const auto& kit=kits[gun];cue(gun>=3?gun+1:gun);fireCD=kit.delay/(1+.04f*ranks[0]);flash=.085f;', ''' const auto& kit=kits[gun];cue(gun>=3?gun+1:gun);fireCD=kit.delay/(1+.04f*ranks[0]);flash=.085f;
 if(booms.size()<60)booms.push_back({source+dir(aim)*.62f,0,gun==2||gun==3?.075f:.05f,gun==2?.62f:gun==3?.85f:gun==1?.42f:.36f,rnd(0,6.28f),1,true});''')

# Bullets and sparks become screen-space glowing streaks.
r(' for(auto& s:shots){if(s.id<3){\n V d=s.v.unit();rod(s.p-d*.21f,s.p,.051f,0xbc9151,2,3);\n ball(s.p,.061f,.061f,.061f,0xffe6ad,1,3);continue;}',
  ' for(auto& s:shots){if(s.id<3)continue;')
r(' for(auto& s:sparks)glowLine(s.p-s.v*.036,s.p,.063,s.col,1.24);\n', '')

# Loader, projection and drawing.
r('void render(){invDist=0;', '''int loadTGA(const wstring& path,GLuint& tex){
 FILE* f=_wfopen(path.c_str(),L"rb");if(!f)return 0;
 unsigned char h[18];if(fread(h,1,18,f)!=18||h[2]!=2||h[16]!=32){fclose(f);return 0;}
 int w=h[12]|h[13]<<8,hh=h[14]|h[15]<<8;vector<unsigned char> px(size_t(w)*hh*4);
 fseek(f,18+h[0],SEEK_SET);size_t n=fread(px.data(),1,px.size(),f);fclose(f);if(n!=px.size())return 0;
 if(h[17]&32)for(int y=0;y<hh/2;y++)swap_ranges(px.begin()+size_t(y)*w*4,px.begin()+size_t(y+1)*w*4,px.begin()+size_t(hh-1-y)*w*4);
 glGenTextures(1,&tex);glBindTexture(GL_TEXTURE_2D,tex);
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,w,hh,0,GL_BGRA,GL_UNSIGNED_BYTE,px.data());GenerateMipmap(GL_TEXTURE_2D);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
 for(int k:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(GL_TEXTURE_2D,k,GL_CLAMP_TO_EDGE);
 glBindTexture(GL_TEXTURE_2D,0);return 1;}
void loadFX(){
 wchar_t path[2048];GetModuleFileNameW(nullptr,path,2048);wstring base(path);base.resize(base.find_last_of(wchar_t(92))+1);
 loadTGA(base+L"assets/fx/Explosion01_5x5.tga",fxTex[0]);loadTGA(base+L"assets/fx/Explosion02_5x5.tga",fxTex[1]);
 // Soft round glow for tracers and sparks.
 vector<unsigned char> g(64*64*4);
 for(int y=0;y<64;y++)for(int x=0;x<64;x++){float dx=(x-31.5f)/31.5f,dy=(y-31.5f)/31.5f,r=sat(1-sqrtf(dx*dx+dy*dy));
 unsigned char* p=&g[(y*64+x)*4];p[0]=p[1]=p[2]=255;p[3]=(unsigned char)(255*r*r*(.4f+.6f*r));}
 glGenTextures(1,&glowTex);glBindTexture(GL_TEXTURE_2D,glowTex);
 glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,64,64,0,GL_RGBA,GL_UNSIGNED_BYTE,g.data());
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
 for(int k:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(GL_TEXTURE_2D,k,GL_CLAMP_TO_EDGE);glBindTexture(GL_TEXTURE_2D,0);}
// World point -> NDC position and NDC size of one world unit (horizontal).
bool toScreen(V p,float& x,float& y,float& unit){
 if(fpsView){float c[4];clipOf(p,c);if(c[3]<.08f)return false;x=c[0]/c[3];y=c[1]/c[3];unit=projScale/c[3]*height/width;}
 else{V q=localXY(p);float w=max(.03f,1-invDist*eyeDepth(q));V sp=screenPoint(p);x=sp.x/cw;y=-sp.y/ch;unit=1/(cw*w);}
 return abs(x)<1.6f&&abs(y)<1.6f;}
void streak(V a,V b,float width,int col,float alpha){
 float ax,ay,au,bx,by,bu;if(!toScreen(a,ax,ay,au)||!toScreen(b,bx,by,bu))return;
 float asp=float(width)/height,dx=(bx-ax)*asp,dy=by-ay,l=max(1e-5f,sqrtf(dx*dx+dy*dy));
 float nx=-dy/l,ny=dx/l;V c=rgb(col);
 float wa=width*au,wb=width*bu;
 glColor4f(c.x,c.y,c.z,0);glTexCoord2f(0,.5f);glVertex2f(ax+nx*wa,ay+ny*wa*asp);glTexCoord2f(1,.5f);glVertex2f(ax-nx*wa,ay-ny*wa*asp);
 glColor4f(c.x,c.y,c.z,alpha);glTexCoord2f(1,.5f);glVertex2f(bx-nx*wb,by-ny*wb*asp);glTexCoord2f(0,.5f);glVertex2f(bx+nx*wb,by+ny*wb*asp);}
void sprite(V p,float size,float spin,float u0,float v0,float du,float dv,float r,float g,float b,float a){
 float x,y,unit;if(!toScreen(p,x,y,unit))return;
 float h=size*unit,asp=float(width)/height,cx=cosf(spin)*h,sx=sinf(spin)*h;
 glColor4f(r,g,b,a);
 glTexCoord2f(u0,v0);glVertex2f(x+(-cx+sx),y+(-sx-cx)*asp);
 glTexCoord2f(u0+du,v0);glVertex2f(x+(cx+sx),y+(sx-cx)*asp);
 glTexCoord2f(u0+du,v0+dv);glVertex2f(x+(cx-sx),y+(sx+cx)*asp);
 glTexCoord2f(u0,v0+dv);glVertex2f(x+(-cx-sx),y+(-sx+cx)*asp);}
void drawSprites(){
 if(lab||showroom||stage==MENU)return;
 glMatrixMode(GL_PROJECTION);glLoadIdentity();glMatrixMode(GL_MODELVIEW);glLoadIdentity();
 glDisable(GL_DEPTH_TEST);glDepthMask(0);glEnable(GL_BLEND);glEnable(GL_TEXTURE_2D);ActiveTexture(GL_TEXTURE0);
 // Explosions: smoke darkens, fire glows.
 for(auto& b:booms)if(!b.flash&&fxTex[b.sheet]){
 glBindTexture(GL_TEXTURE_2D,fxTex[b.sheet]);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glBegin(GL_QUADS);
 int fr=min(24,int(b.age/b.life*25));float t=b.age/b.life;
 sprite(b.p,b.size*(.8f+.45f*t),b.spin,(fr%5)*.2f,1-(fr/5+1)*.2f,.2f,.2f,1,1,1,min(1.f,(1-t)*3.f));glEnd();}
 // Additive: muzzle flashes, bright cores of fresh explosions, tracers, sparks.
 glBlendFunc(GL_SRC_ALPHA,GL_ONE);
 for(auto& b:booms)if(fxTex[1]&&(b.flash||b.age<.25f)){
 glBindTexture(GL_TEXTURE_2D,fxTex[1]);glBegin(GL_QUADS);
 float t=b.flash?b.age/b.life:b.age/.25f;int fr=b.flash?min(3,int(t*4)):min(4,int(t*5));
 sprite(b.p,b.size*(b.flash?.8f+.5f*t:.55f),b.spin,(fr%5)*.2f,.8f,.2f,.2f,1,.92f,.75f,(1-t)*(b.flash?1.f:.8f));glEnd();}
 glBindTexture(GL_TEXTURE_2D,glowTex);glBegin(GL_QUADS);
 for(auto& s:shots)if(s.id<3){V d=s.v*(1/max(1.f,s.v.len()));
 streak(s.p-d*2.2f,s.p,.16f,s.color,.55f);streak(s.p-d*1.1f,s.p,.05f,0xfff6e0,.95f);}
 for(auto& s:shots)if(s.id>=3){V d=s.v*(1/max(1.f,s.v.len()));streak(s.p-d*1.6f,s.p,kits[s.id].size*2.4f,s.color,.7f);}
 for(auto& s:sparks)streak(s.p-s.v*.045f,s.p,.09f,s.col,.9f);
 glEnd();
 glDisable(GL_TEXTURE_2D);glBindTexture(GL_TEXTURE_2D,0);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(1);glColor4f(1,1,1,1);}
void render(){invDist=0;''')
r(' paint();\n}\n', ' paint();\n drawSprites();\n}\n')
r('setup();loadClub();loadBank();fontInit();', 'setup();loadClub();loadBank();loadFX();fontInit();')

# Version
r('L"0.22",gold', 'L"0.23",gold'); r('К версии 0.22', 'К версии 0.23'); r('BUILD  0.22', 'BUILD  0.23')
r('0.22   /   Viewpoint', '0.23   /   Impact')
f.write_text(s, 'utf8')
print('ok')
