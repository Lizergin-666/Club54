# 0.32 part 2: blood spray + mist on hits, gibs, explosion shockwave distortion instead of the smoke cloud.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('vector<DropFX> drops;vector<Stain> stains;vector<Nova> novas;','''vector<DropFX> drops;vector<Stain> stains;vector<Nova> novas;
// Soft puffs (blood mist, smoke) and screen-space shock waves.
struct Puff{V p,v;float age,life,size,grow,alpha;int color;};vector<Puff> puffs;
struct Wave{V p;float age,life,radius;};vector<Wave> shockwaves;''')
r('void clearFX(){booms.clear();drops.clear();stains.clear();novas.clear();flash=0;}','void clearFX(){booms.clear();drops.clear();stains.clear();novas.clear();puffs.clear();shockwaves.clear();flash=0;}')
r('drops.size()<64','drops.size()<420',2)
# Hit spray.
r(''' splatter(p+Z*(standing(e)+1.08f),push,dead,id);''',''' splatter(p+Z*(standing(e)+1.08f),push,dead,id);
 if(blood){// Exit-wound spray: a fan of fine droplets, a red mist and a thin wisp of smoke.
 V c=p+Z*(standing(e)+1.1f),u=push.len()>.1f?push.unit():dir(e.angle+pi);u.z=0;u=u.unit();V side=cross(Z,u);
 int n=dead?16:9;if(id==2)n+=8;
 for(int i=0;i<n&&drops.size()<420;i++){float a=(noiseFX()-.5f)*1.1f,sp=2.5f+5.5f*noiseFX();
 drops.push_back({c+u*.15f,(u*cosf(a)+side*sinf(a))*sp+Z*(.5f+2.2f*noiseFX()),.35f+.35f*noiseFX(),.022f+.026f*noiseFX(),0,noiseFX()<.5f?0x8c0d1e:0x6b0816,false});}
 if(puffs.size()<160){
 puffs.push_back({c+u*.2f,u*1.8f+Z*.25f,0,.6f,.25f,1.6f,.85f,0x9a1426});
 puffs.push_back({c+u*.35f+side*.1f,u*2.8f+Z*.4f,0,.45f,.18f,1.2f,.7f,0xb81c30});
 puffs.push_back({c,u*.6f+Z*.6f,0,.9f,.2f,1.3f,.28f,0xb0aaa6});}
 // Gibs: shotgun and explosives tear pieces off.
 if(dead&&(id==2||explosive(id))&&blood==2)for(int i=0;i<(explosive(id)?6:3)&&drops.size()<420;i++){float a=(noiseFX()-.5f)*2.2f;
 drops.push_back({c+Z*(noiseFX()-.5f)*.5f,(u*cosf(a)+side*sinf(a))*(3.5f+4*noiseFX())+Z*(2.5f+3*noiseFX()),1.6f,.06f+.06f*noiseFX(),noiseFX()*6,noiseFX()<.6f?0x7a1420:0xb5675a,true});}}''')
# Puff / wave ageing.
r(''' flash=max(0.f,flash-dt);''',''' flash=max(0.f,flash-dt);
 for(int i=int(puffs.size())-1;i>=0;--i){auto& q=puffs[i];q.age+=dt;q.p+=q.v*dt;q.v=q.v*expf(-dt*3.5f);if(q.age>=q.life){q=puffs.back();puffs.pop_back();}}
 for(int i=int(shockwaves.size())-1;i>=0;--i){auto& w=shockwaves[i];w.age+=dt;if(w.age>=w.life){w=shockwaves.back();shockwaves.pop_back();}}''')
# Explosion: no smoke flipbook; a short fireball, a shock wave, a scorch mark and dust.
r(''' if(booms.size()<40){booms.push_back({b.p+Z*.5f,0,b.id==3?1.15f:.9f,radius*(b.id==3?.78f:.66f),rnd(0,6.28f),int(rng()%2),false});
 booms.push_back({b.p+Z*.6f,0,.12f,radius*.55f,rnd(0,6.28f),1,true});}''',''' if(booms.size()<40){booms.push_back({b.p+Z*.6f,0,.16f,radius*.62f,rnd(0,6.28f),1,true});
 booms.push_back({b.p+Z*.4f,0,.24f,radius*.38f,rnd(0,6.28f),1,true});}
 if(shockwaves.size()<8)shockwaves.push_back({b.p+Z*.3f,0,.55f,radius*1.9f});
 if(stains.size()<600)stains.push_back({V{b.p.x,b.p.y,0.f},0,radius*.42f,rnd(0,6.28f),0x1c1414});
 for(int i=0;i<10&&puffs.size()<160;i++){V u=dir(i*.63f+rnd(0,.4f));
 puffs.push_back({b.p+u*.3f,u*(5.f+3*noiseFX())+Z*.3f,0,.7f,.3f,1.4f,.22f,0x8d8580});}''')
# Explosion glow: only the quick flash; no ring and spokes.
r(''' spot(a.p,.7f+r*1.22f,a.color,1.85f*(1-t));spot(a.p,.36f+r*.67f,0xfff1bb,1.8f*(1-t)*(1-t));
 ring(a.p,r+.16f,a.color,1.62f*(1-t));
 for(int j=0;j<15;j++){V u=dir(j*2.4f);u.z=.22f+sinf(float(j)*4)*.4f;
 glowLine(a.p+u*r*.69f,a.p+u*r*(1+.13f*cosf(float(j))),.12f*(1-t),j%2?a.color:ivory,1.6f*(1-t));}}''',''' float k=sat(1-t*2.2f);spot(a.p,.6f+r*.9f,0xffc27a,1.6f*k*k);spot(a.p,.3f+r*.4f,0xfff1d0,1.8f*k*k*k);}''')
# Draw puffs (alpha blended soft sprites) before additive tracers.
r(''' // Additive: muzzle flashes, bright cores of fresh explosions, tracers, sparks.''',''' if(glowTex&&!puffs.empty()){glBindTexture(GL_TEXTURE_2D,glowTex);glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glBegin(GL_QUADS);
 for(auto& q:puffs){float t=q.age/q.life;auto c=rgb(q.color);float a=q.alpha*(1-t)*(1-t)*sat(q.age*30);
 sprite(q.p,q.size+(q.grow-q.size)*(1-(1-t)*(1-t)),q.age*.8f,0,0,1,1,c.x,c.y,c.z,a);}glEnd();}
 // Additive: muzzle flashes, bright cores of fresh explosions, tracers, sparks.''')
# Shock wave in the grade pass.
r(''' if(fabsf(bright-1)<.005f&&fabsf(gammaV-1)<.005f&&fabsf(satV-1)<.005f)return;''',''' if(fabsf(bright-1)<.005f&&fabsf(gammaV-1)<.005f&&fabsf(satV-1)<.005f&&shockwaves.empty())return;''')
r(''' in vec2 uv;out vec4 frag;uniform sampler2D scene;uniform vec4 g;
 void main(){vec3 c=texture(scene,uv).rgb*g.x;''',''' in vec2 uv;out vec4 frag;uniform sampler2D scene;uniform vec4 g;uniform vec4 wv[4];uniform vec4 px;
 void main(){vec2 q=uv;
 // Shock rings: a thin band refracts the image outward, with a faint bright rim.
 float rim=0.;
 for(int i=0;i<4;i++){if(wv[i].w<=0.)continue;vec2 d=gl_FragCoord.xy-wv[i].xy;float l=length(d),w=max(10.,wv[i].z*.16);
 float b=(l-wv[i].z)/w,band=exp(-b*b*2.5)*sign(-b);q-=normalize(d+1e-4)*band*wv[i].w*w*px.xy*1.4;rim+=exp(-b*b*4.)*wv[i].w*.08;}
 vec3 c=texture(scene,q).rgb*g.x+rim;''')
r('''Uniform4f(GetUniformLocation(gradeProg,"g"),bright,gammaV,satV,0);''','''Uniform4f(GetUniformLocation(gradeProg,"g"),bright,gammaV,satV,0);
 for(int i=0;i<4;i++){float a[4]={0,0,0,0};
 if(i<int(shockwaves.size())){auto& w=shockwaves[i];float t=w.age/w.life;V c=screenPoint(w.p),e=screenPoint(w.p+V{w.radius*(1-(1-t)*(1-t)*(1-t)),0,0});
 if(c.x<1e3f){float sx=width/(2*cw),sy=height/(2*ch);a[0]=(c.x+cw)*sx;a[1]=height-(c.y+ch)*sy;a[2]=max(4.f,(e-c).len()*sx);a[3]=(1-t)*(1-t);}}
 Uniform4f(GetUniformLocation(gradeProg,("wv["+to_string(i)+"]").c_str()),a[0],a[1],a[2],a[3]);}
 Uniform4f(GetUniformLocation(gradeProg,"px"),1.f/width,1.f/height,0,0);''')
r(''' glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);gradeW=width;gradeH=height;}''',''' glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
 glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);gradeW=width;gradeH=height;}''')
f.write_text(s,'utf8');print('ok')
