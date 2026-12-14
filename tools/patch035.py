# 0.35: Mixamo bodies (texture colour per vertex in rest.z, per-guest tint on top/bottoms).
import re
p='source/club.cpp';s=open(p,encoding='utf8').read()
def r(old,new,n=1):
    global s;c=s.count(old);assert c==n,(c,old[:80]);s=s.replace(old,new)
r(r''' int region=int(zone*.001+.5);
 localPos=rest*.0001; if(region<=5)fabric=8.; if(region==1)col=vec3(.89,.53,.35);
 if(region==2)col=vec3(.046,.033,.083);
 if(region==3)col=tint.rgb*1.22;
 if(region==4)col=vec3(.052,.035,.091);
 if(region==5)col=tint.rgb*.92;
 if(region==6)col=tint.rgb*.32+vec3(.043,.017,.026);
 if(tint.r>.99&&tint.g>.93&&tint.b>.84){
 if(region==6)col=vec3(.032,.017,.047);
 if(region==4||region==5)col=vec3(.95,.55,.045);
 if(region==3)col=vec3(1.,.97,.91);}''',
r''' int region=int(zone*.001+.5);float detail=(zone-float(region)*1000.)*.01;
 // Texture colour baked as RGB565 (sRGB) in rest.z; clothes take the guest tint with the texture's shading.
 int c565=int(rest.z<0.?rest.z+65536.:rest.z);
 vec3 tex=pow(vec3(float((c565>>11)&31)/31.,float((c565>>5)&63)/63.,float(c565&31)/31.),vec3(2.2));
 localPos=rest*.0001;col=tex*.92;
 if(region==3)col=mix(tex,tint.rgb*1.1*detail,.8);
 if(region==5)col=mix(tex,tint.rgb*.85*detail,.7);
 if(tint.r>.99&&tint.g>.93&&tint.b>.84){
 if(region==5)col=vec3(.95,.55,.045)*detail;
 if(region==3)col=vec3(1.,.97,.91)*detail;}''')
r("float knee=female?.535:.542;","float knee=female?.53:.519;",2)
r("float elbow=female?.392:.463;","float elbow=female?.414:.472;",2)
s=s.replace('"0.34"','"0.35"').replace('Grain','Faces')
open(p,'w',encoding='utf8').write(s)
# second pass
s=open(p,encoding='utf8').read()
r(" localPos=rest*.0001;col=tex*.92;"," localPos=rest*.0001;col=tex*(region==1?1.25:region==6?1.1:.95);")
r('L"0   DJ     /     Quaternius    "','L"0   DJ     /     Mixamo    "')
r("return double(rigFull)*892+double(rigCoarse)*150;","return double(rigFull)*dancers[2].nv+double(rigCoarse)*dancers[4].nv;")
open(p,'w',encoding='utf8').write(s)
