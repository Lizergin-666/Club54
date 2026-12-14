# 0.34: material textures (textures.dat, ambientCG CC0) with world-space triplanar mapping; textured bar, wall, booths, trusses.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('A(PFNGLGENERATEMIPMAPPROC,GenerateMipmap)','A(PFNGLGENERATEMIPMAPPROC,GenerateMipmap) A(PFNGLTEXIMAGE3DPROC,TexImage3D)')
# Vertex: material layer from kind 40..45.
r(''' if(mode>=100.){mode-=100.;if(deep==0)gl_Position.z-=1.05/300.;}
 fabric=mode>=20.?mode-19.:0.;''',''' if(mode>=100.){mode-=100.;if(deep==0)gl_Position.z-=1.05/300.;}
 texL=-1.;if(mode>=40.&&mode<50.){texL=mode-40.;mode=texL==3.?2.:0.;}
 fabric=mode>=20.?mode-19.:0.;''')
r('''void main(){
 vec3 w=o+mat3(a,b,c)*pos;''','''flat out float texL;
void main(){
 vec3 w=o+mat3(a,b,c)*pos;''')
r('''void main(){
 if(revealDJ!=0){''','''flat in float texL;uniform sampler2DArray matTex;uniform vec4 matMean[6];
void main(){
 if(revealDJ!=0){''')
r(''' vec3 albedo=col;
 if(fabric==8.&&''',''' vec3 albedo=col;
 if(texL>=0.){// Triplanar material detail in world space; tint keeps the scene palette.
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));vec3 bw=pow(abs(n),vec3(4.));bw/=bw.x+bw.y+bw.z;
 float sc=texL==1.?.42:texL==0.?.55:texL==3.?.5:.7;int L=int(texL+.5);
 vec3 t=texture(matTex,vec3(world.yz*sc,texL)).rgb*bw.x+texture(matTex,vec3(world.xz*sc,texL)).rgb*bw.y+texture(matTex,vec3(world.xy*sc,texL)).rgb*bw.z;
 albedo*=clamp(t/max(vec3(.03),matMean[L].rgb),0.,2.6);}
 if(fabric==8.&&''')
# Texture array loading after the GL setup.
r(''' initShadow();
 glGenTextures(1,&colorGrab);''',''' initShadow();
 {// Material textures (unit 7).
 wchar_t path[2048];GetModuleFileNameW(nullptr,path,2048);wstring base(path);base.resize(base.find_last_of(wchar_t(92))+1);
 FILE* t=_wfopen((base+L"textures.dat").c_str(),L"rb");int n=0,sz=0;
 if(t&&fread(&n,4,1,t)==1&&fread(&sz,4,1,t)==1&&n>0&&n<=6&&sz>0&&sz<=2048){
 vector<unsigned char> px(size_t(n)*sz*sz*3);bool ok=true;
 for(int i=0;i<n&&ok;i++){ok=fread(matMean[i],4,3,t)==3&&fread(&px[size_t(i)*sz*sz*3],1,size_t(sz)*sz*3,t)==size_t(sz)*sz*3;}
 if(ok){GLuint tex;glGenTextures(1,&tex);ActiveTexture(GL_TEXTURE7);glBindTexture(GL_TEXTURE_2D_ARRAY,tex);
 glPixelStorei(GL_UNPACK_ALIGNMENT,1);TexImage3D(GL_TEXTURE_2D_ARRAY,0,GL_SRGB8,sz,sz,n,0,GL_RGB,GL_UNSIGNED_BYTE,px.data());
 glTexParameteri(GL_TEXTURE_2D_ARRAY,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);glTexParameteri(GL_TEXTURE_2D_ARRAY,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
 glTexParameterf(GL_TEXTURE_2D_ARRAY,0x84FE,8.f);GenerateMipmap(GL_TEXTURE_2D_ARRAY);ActiveTexture(GL_TEXTURE0);materials=true;
 for(int i=0;i<n;i++)for(int c=0;c<3;c++)matMean[i][c]=powf(matMean[i][c],2.2f);}}
 if(t)fclose(t);}
 glGenTextures(1,&colorGrab);''')
r('bool settingsOpen=false;','bool settingsOpen=false;bool materials=false;float matMean[6][3]={};')
# Uniforms for the model program.
r(''' Uniform4f(GetUniformLocation(p,"clk"),clockT,beat,fx?1:.15,metalFloor?1:0);''',''' Uniform4f(GetUniformLocation(p,"clk"),clockT,beat,fx?1:.15,metalFloor?1:0);
 if(p==modelP){Uniform1i(GetUniformLocation(p,"matTex"),7);for(int i=0;i<6;i++)Uniform4f(GetUniformLocation(p,("matMean["+to_string(i)+"]").c_str()),matMean[i][0],matMean[i][1],matMean[i][2],0);}''')
# Materials in the scene (only when the textures loaded).
r(''' float x=i;box({x,-24.7f,1.2},1.02,1.05,1.2,0x321b2d);
 box({x,-24.6f,2.45},1.015,1.14,.105,0x563632,0);''',''' float x=i;box({x,-24.7f,1.2},1.02,1.05,1.2,materials?0x5a3418:0x321b2d,materials?40:0);
 box({x,-24.6f,2.45},1.015,1.14,.105,materials?0x7a4a26:0x563632,materials?40:0);''')
r(''' box({x,float(i),.53},.81,1.95,.5,0x941731);
 box({x+.63f*j,float(i),1.18f},.24,2.02,.67,0x700c2b);
 for(int s:{-1,1})box({x,float(i)+s*1.85f,.91},.84,.18,.49,0xac1832);}}''',''' float lk=materials?42:0;
 box({x,float(i),.53},.81,1.95,.5,0x941731,lk);
 box({x+.63f*j,float(i),1.18f},.24,2.02,.67,0x700c2b,lk);
 for(int s:{-1,1})box({x,float(i)+s*1.85f,.91},.84,.18,.49,0xac1832,lk);}}''')
r(''' for(float q:{-.25f,.25f})rod(base+Y*q,base+Y*q+Z*5,.092,steel,2);
 for(int k=0;k<5;k++)rod(base+Z*k+Y*.25,base+Z*(k+1)-Y*.25,.038,steel,2);''',''' for(float q:{-.25f,.25f})rod(base+Y*q,base+Y*q+Z*5,.092,steel,materials?43:2);
 for(int k=0;k<5;k++)rod(base+Z*k+Y*.25,base+Z*(k+1)-Y*.25,.038,steel,materials?43:2);''')
# Brick wall behind the bar and the equalizer.
r(''' V disco={0,-24.8,4.25};''',''' if(materials)for(int i=-34;i<=34;i+=4)if(visible({float(i),-29},6))box({float(i),-29.2f,4.f},2.f,.3f,4.f,0x4a3a36,41);
 V disco={0,-24.8,4.25};''')
r(''' ball(p+Z*.94f,1.02,1.02,.095,0x9a6433,2);''',''' ball(p+Z*.94f,1.02,1.02,.095,0x9a6433,materials?40:2);''')
r(''' box(p+Y*2.65f+Z*.44f,2.12,.68,.38,0x77182f);
 box(p+Y*3.15f+Z*.94f,2.12,.22,.61,0x580f29);''',''' box(p+Y*2.65f+Z*.44f,2.12,.68,.38,0x77182f,materials?42:0);
 box(p+Y*3.15f+Z*.94f,2.12,.22,.61,0x580f29,materials?42:0);''')
r('L"0.33",gold','L"0.34",gold');r('К версии 0.33','К версии 0.34');r('BUILD  0.33','BUILD  0.34');r('0.33   /   Arms','0.34   /   Grain')
f.write_text(s,'utf8');print('ok')
