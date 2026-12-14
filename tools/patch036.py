# 0.36: six extra Mixamo characters from people.dat; one body per guest look.
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'source'/'club.cpp';s=p.read_text('utf8')
def r(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
r("struct Dancer{GLuint va;int nv,ni;vector<Inst> poses[FRAMES];V anchors[FRAMES][15];V shoes[FRAMES][2];} dancers[6];",
"""struct Dancer{GLuint va;int nv,ni;vector<Inst> poses[FRAMES];V anchors[FRAMES][15];V shoes[FRAMES][2];} dancers[6+3*6];
// Bodies 0/1 are Brian and Megan (club.dat). Bodies 2.. come from people.dat: near, crowd, far mesh each.
int extraBodies=0,bodySex[8]={0,1};
Dancer& meshOf(int body,int lod){return body<2?dancers[body+2*lod]:dancers[6+3*(body-2)+lod];}
int bodyOf(int look){
 // Remy, James, Leonard, Louise, Kate, Sophie are bodies 2..7. Looks 0, 7 and the DJ/staff stay Brian/Megan.
 static const int want[12]={0,1,2,3,5,6,4,0,7,2,0,0};
 int sex=look==1||look==4||look==5||look==8,b=want[look<0||look>11?0:look];
 return b>=2&&b-2<extraBodies&&bodySex[b]==sex?b:sex;}
void uploadMesh(Dancer& d,const vector<unsigned short>& ix,const vector<short>& data,bool shoes){
 if(shoes)for(int f=0;f<FRAMES;f++)for(int side=0;side<2;side++){
 float bottom=1e3;V sum{};int count=0;
 for(int pass=0;pass<2;pass++)for(int i=0;i<d.nv;i++){
 auto pt=&data[(size_t(f)*d.nv+i)*10];
 if(pt[8]>2000||int(pt[7]>0)!=side)continue;
 float z=pt[2]*.0001f;
 if(!pass)bottom=min(bottom,z);
 else if(z<bottom+.038f){sum+=V{pt[0]*.0001f,pt[1]*.0001f,0};count++;}}
 V q=count?sum*(1.f/count):d.anchors[f][13+side];q.z=count?bottom:0;d.shoes[f][side]=q;}
 GenVertexArrays(1,&d.va);BindVertexArray(d.va);
 GLuint vb,eb;GenBuffers(1,&eb);BindBuffer(GL_ELEMENT_ARRAY_BUFFER,eb);
 BufferData(GL_ELEMENT_ARRAY_BUFFER,ix.size()*2,ix.data(),GL_STATIC_DRAW);
 GenBuffers(1,&vb);BindBuffer(GL_ARRAY_BUFFER,vb);BufferData(GL_ARRAY_BUFFER,data.size()*2,data.data(),GL_STATIC_DRAW);
 for(int i:{0,1,7}){EnableVertexAttribArray(i);VertexAttribPointer(i,i==7?1:3,GL_SHORT,false,20,(void*)(size_t)(i==7?12:i*6));}
 EnableVertexAttribArray(8);VertexAttribPointer(8,3,GL_SHORT,false,20,(void*)14);
 BindBuffer(GL_ARRAY_BUFFER,ib);
 EnableVertexAttribArray(9);VertexAttribPointer(9,3,GL_FLOAT,false,sizeof(Inst),(void*)64);VertexAttribDivisor(9,1);
 for(int i=2;i<=6;i++){EnableVertexAttribArray(i);VertexAttribPointer(i,i==6?4:3,GL_FLOAT,false,sizeof(Inst),(void*)(size_t)((i-2)*12));VertexAttribDivisor(i,1);}}""")
r(""" if(g)fclose(g);}
 BindVertexArray(0);""",""" if(g)fclose(g);}
 if(farLOD){FILE* q=openFile(L"people.dat");char tag[4];int cnt=0;
 if(q&&fread(tag,1,4,q)==4&&!memcmp(tag,"PPL1",4)&&fread(&cnt,4,1,q)==1)
 for(int b=0;b<cnt&&b<6;b++){int sex=0;bool ok=fread(&sex,4,1,q)==1;
 for(int lod=0;lod<3&&ok;lod++){auto& d=dancers[6+3*b+lod];int nv=0,ni=0;
 ok=fread(&nv,4,1,q)==1&&fread(&ni,4,1,q)==1&&nv>0&&nv<32000&&ni>0&&ni<150000;if(!ok)break;
 vector<unsigned short> ix(ni);vector<short> data(size_t(FRAMES)*nv*10);size_t base=lod==2?FRAMES:BASEF;
 ok=fread(ix.data(),2,ni,q)==size_t(ni)&&fread(data.data(),2,base*nv*10,q)==base*nv*10;
 if(ok&&lod<2)ok=fread(d.anchors,12*15,BASEF,q)==BASEF;
 if(ok&&lod==1){int nv2=0,n=0;ok=fread(&nv2,4,1,q)==1&&fread(&n,4,1,q)==1&&nv2==nv&&n==FRAMES-BASEF&&fread(&data[size_t(BASEF)*nv*10],2,size_t(n)*nv*10,q)==size_t(n)*nv*10&&fread(d.anchors[BASEF],12*15,n,q)==size_t(n);}
 if(!ok)break;
 if(lod==0)for(int i=BASEF;i<FRAMES;i++){int src=i>=SLIDEF&&i<CRAWLF?200+(i-SLIDEF)*2:168+(i-BASEF)%32;
 copy_n(&data[size_t(src)*nv*10],nv*10,&data[size_t(i)*nv*10]);memcpy(d.anchors[i],d.anchors[src],sizeof(d.anchors[i]));}
 if(lod==2){auto& low=dancers[6+3*b+1];memcpy(d.anchors,low.anchors,sizeof(d.anchors));memcpy(d.shoes,low.shoes,sizeof(d.shoes));}
 d.nv=nv;d.ni=ni;uploadMesh(d,ix,data,lod<2);}
 if(!ok)break;bodySex[2+b]=sex;extraBodies=b+1;}
 if(q)fclose(q);}
 BindVertexArray(0);""")
r(" auto& mesh=dancers[sex+(lab?0:coarse?4:2)];"," auto& mesh=meshOf(bodyOf(look),lab?0:coarse?2:1);")
r(" auto& pose=dancers[2+femaleLook(g.type)].anchors[bodyFrame(g)];"," auto& pose=meshOf(bodyOf(g.type),1).anchors[bodyFrame(g)];")
r(" auto& d=dancers[femaleLook(id)+(farMesh?4:heroClimb?2:(showroom||dj||staff||lab||(p-hero).len()<4.f)?0:2)];",
  " auto& d=meshOf(bodyOf(id),farMesh?2:heroClimb?1:(showroom||dj||staff||lab||(p-hero).len()<4.f)?0:1);")
r(" if(!mainView&&i==138&&farLOD&&(di==2||di==3)){auto& c=dancers[di+2];",
  " int fi=di==2||di==3?di+2:di>=6&&(di-6)%3==1?di+1:-1;\n if(!mainView&&i==138&&farLOD&&fi>=0&&dancers[fi].va){auto& c=dancers[fi];")
s=s.replace("/   0.35   /   Faces","/   0.36   /   Crowd").replace("BUILD  0.35","BUILD  0.36").replace("К версии 0.35","К версии 0.36")
p.write_text(s,'utf8');print('ok')
