# 0.31: wheel always zooms; heap bleaching fades in over ~2 s from the moment a body settles;
# AK/pistol hits keep the runner's momentum, shotgun knockback halved; blood when bullets hit the heap.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('float topZoom=1,chaseDist=9;','float topZoom=1,chaseDist=9,shoulderDist=3.9f,fpFov=80;')
r(''' if(!fpsView&&playView&&!overview&&!camLocked&&!panel()&&!choosing){topZoom=clamp(topZoom*(in?.9f:1.11f),.5f,2.3f);return 0;}}
 if(!turning&&!choosing&&!panel()&&!lab&&!showroom&&stage!=BENCH&&!freezeScene)selectKit((gun+(GET_WHEEL_DELTA_WPARAM(k)>0?5:1))%6);return 0;''',''' if(camMode==1&&fpsView){shoulderDist=clamp(shoulderDist*(in?.88f:1.14f),1.6f,12.f);return 0;}
 if(camMode==2&&fpsView){fpFov=clamp(fpFov+(in?-6.f:6.f),40.f,100.f);return 0;}
 if(!fpsView&&!panel()&&!choosing){topZoom=clamp(topZoom*(in?.9f:1.11f),.5f,2.3f);saveSettings();return 0;}
 return 0;}''')
r('''V eye=camMode==2?hero+Z*(foot+2.05f)+flat*.22f:hero+Z*(foot+1.9f)-look*3.9f+right*1.55f+Z*.3f;''','''V eye=camMode==2?hero+Z*(foot+2.05f)+flat*.22f:hero+Z*(foot+1.9f)-look*shoulderDist+right*1.55f+Z*.3f;''')
r('''buildView(eye,look,camMode==2?80.f:camMode>=3?72.f:68.f,''','''buildView(eye,look,camMode==2?fpFov:camMode>=3?72.f:68.f,''')
# Bleaching: the heap's relief grade only reaches a body as it settles (fade comes from pile()).
r(''' if(reliefOn==1&&actor==2){
 vec4 hill=texture(terrainTex,(world.xy+vec2(36,27))/vec2(73.6,54.4));''',''' vec3 freshCol=albedo;
 if(reliefOn==1&&actor==2){
 vec4 hill=texture(terrainTex,(world.xy+vec2(36,27))/vec2(73.6,54.4));''')
r(''' }else if(reliefOn==1&&actor==1){
 albedo*=.96;''',''' }else if(reliefOn==1&&actor==1){
 albedo*=.96;''')
a=s.index(' vec3 freshCol=albedo;')
b=s.index(' }else if(reliefOn==1&&actor==1){',a)
s=s[:b]+' albedo=mix(freshCol,albedo,clamp(fade/.42,0.,1.));\n'+s[b:]
# fade of settled bodies is also the bleach clock in the 3D views; active ragdolls stay in colour (fade 0).
# Momentum on hits.
r(''' knock(j,push,explosive(id)?4:id==2?2:(id==1||id==4)?3:1);kills++;''',''' // Pistol and AK: the runner keeps going a little; shotgun throws back half as hard as before.
 if(id==0||id==1){V run=e.v;run.z=0;push=run*.9f+push*.12f;}else if(id==2)push=push*.5f;
 knock(j,push,explosive(id)?4:id==2?2:(id==1||id==4)?3:1);kills++;''')
# Blood when a bullet hits the heap.
r(''' if(stage!=RIDGE&&b.id!=1&&b.ttl>0&&b.p.z<ground(b.p)){''',''' {bool inside=stage==RIDGE&&!explosive(b.id)&&b.ttl>0&&b.p.z<pathHeight(b.p)-.05f&&b.p.z>.15f;bool entered=inside&&!b.buried;b.buried=inside;
 if(entered){
 // Into the heap: a splash of blood; only the AK goes on through.
 splatter(b.p+Z*.05f,V{-b.v.x,-b.v.y,0}.unit()*1.5f,false,b.id);
 if(blood==2&&drops.size()<64)for(int q=0;q<3;q++)drops.push_back({b.p+Z*.05f,dir(noiseFX()*6.28f)*2.2f+Z*(2.5f+2*noiseFX()),1.1f,.08f,noiseFX()*6,0x7a0c1e,true});
 if(b.id!=1)b.ttl=0;}}
 if(stage!=RIDGE&&b.id!=1&&b.ttl>0&&b.p.z<ground(b.p)){''')
r('L"0.30",gold','L"0.31",gold');r('К версии 0.30','К версии 0.31');r('BUILD  0.30','BUILD  0.31');r('0.30   /   Beam','0.31   /   Mass')
f.write_text(s,'utf8');print('ok')
