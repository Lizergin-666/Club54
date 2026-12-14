# 0.31: save slots. Pause menu: continue / save / load / settings / menu. Main menu: load game.
from pathlib import Path
f=Path('source/club.cpp');s=f.read_text('utf8')
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:90]);s=s.replace(a,b)
r('bool settingsOpen=false;','bool settingsOpen=false;int slotsOpen=0;// 1 save, 2 load\nconstexpr int SLOTS=5;')
r('int rows(){return settingsOpen?5:stage==MENU?6:pauseGame?3:2;}','int rows(){return slotsOpen?SLOTS+1:settingsOpen?5:stage==MENU?7:pauseGame?5:2;}')
# Save / load code, placed before chooseMenu.
r('void chooseMenu(){','''// ---- Save slots: saves/slotN.sav next to the exe. Settled heap, runners, ragdolls, hero, wave, progress.
wstring slotPath(int i){wchar_t path[2048];GetModuleFileNameW(nullptr,path,2048);wstring b(path);b.resize(b.find_last_of(wchar_t(92))+1);
 b+=testing?L"saves_test":L"saves";CreateDirectoryW(b.c_str(),nullptr);return b+L"\\\\slot"+to_wstring(i+1)+L".sav";}
struct SlotHead{char magic[4]={'D','M','S','1'};int stage=0,wave=0,kills=0;float age=0;int bodies=0;SYSTEMTIME when{};};
template<class T>void put(FILE* f,const T& v){static_assert(is_trivially_copyable<T>::value,"pod");fwrite(&v,sizeof(T),1,f);}
template<class T>bool get(FILE* f,T& v){return fread(&v,sizeof(T),1,f)==1;}
template<class T>void putVec(FILE* f,const vector<T>& v){int n=v.size();put(f,n);if(n)fwrite(v.data(),sizeof(T),n,f);}
template<class T>bool getVec(FILE* f,vector<T>& v){int n=0;if(!get(f,n)||n<0||n>2000000)return false;v.resize(n);return !n||fread(v.data(),sizeof(T),n,f)==size_t(n);}
bool slotHead(int i,SlotHead& h){FILE* f=_wfopen(slotPath(i).c_str(),L"rb");if(!f)return false;bool ok=get(f,h)&&!memcmp(h.magic,"DMS1",4);fclose(f);return ok;}
bool canSave(){return pauseGame&&(stage==RIDGE||stage==FIGHT||stage==CLUB);}
bool saveSlot(int i){
 if(!canSave())return false;FILE* f=_wfopen(slotPath(i).c_str(),L"wb");if(!f)return false;
 SlotHead h;h.stage=stage;h.wave=wave;h.kills=kills;h.age=age;int bodies=0;for(auto& c:terrain)bodies+=c.layers;h.bodies=bodies;GetLocalTime(&h.when);put(f,h);
 put(f,hero);put(f,foot);put(f,aim);put(f,gun);put(f,hp);put(f,kills);put(f,age);put(f,clockT);put(f,wave);put(f,waveAge);put(f,peak);put(f,spawnCD);
 put(f,autoFire);put(f,edgeTurn);put(f,trackZ);put(f,buried);put(f,countGoal);put(f,lvl);put(f,xp);put(f,ranks);put(f,dropAt);put(f,bonusIndex);put(f,camMode);put(f,crowdStop);
 putVec(f,guests);putVec(f,falls);putVec(f,active);
 for(auto& c:terrain){put(f,c.layers);put(f,c.h);put(f,c.top);putVec(f,c.frozen);}
 bool ok=!ferror(f);fclose(f);return ok;}
bool loadSlot(int i){
 SlotHead h;if(!slotHead(i,h))return false;FILE* f=_wfopen(slotPath(i).c_str(),L"rb");if(!f)return false;get(f,h);
 beginMode(Stage(h.stage));pauseGame=false;slotsOpen=0;settingsOpen=false;bool ok=true;
 ok&=get(f,hero);ok&=get(f,foot);ok&=get(f,aim);ok&=get(f,gun);ok&=get(f,hp);ok&=get(f,kills);ok&=get(f,age);ok&=get(f,clockT);ok&=get(f,wave);ok&=get(f,waveAge);ok&=get(f,peak);ok&=get(f,spawnCD);
 ok&=get(f,autoFire);ok&=get(f,edgeTurn);ok&=get(f,trackZ);ok&=get(f,buried);ok&=get(f,countGoal);ok&=get(f,lvl);ok&=get(f,xp);ok&=get(f,ranks);ok&=get(f,dropAt);ok&=get(f,bonusIndex);ok&=get(f,camMode);ok&=get(f,crowdStop);
 ok&=getVec(f,guests);ok&=getVec(f,falls);ok&=getVec(f,active);
 for(auto& c:terrain){if(!ok)break;ok&=get(f,c.layers);ok&=get(f,c.h);ok&=get(f,c.top);ok&=getVec(f,c.frozen);}
 fclose(f);if(!ok){beginMode(MENU);return false;}
 fill(begin(dirty),end(dirty),true);rebuild=true;fpsView=camMode!=0;return true;}
wstring slotLabel(int i){SlotHead h;if(!slotHead(i,h))return L"СЛОТ "+to_wstring(i+1)+L"     пусто";
 const wchar_t* st=h.stage==RIDGE?L"Стена":h.stage==FIGHT?L"Сет":L"Клуб";wchar_t t[64];swprintf(t,64,L"%02d.%02d %02d:%02d",h.when.wDay,h.when.wMonth,h.when.wHour,h.when.wMinute);
 return L"СЛОТ "+to_wstring(i+1)+L"   "+st+L"   волна "+to_wstring(h.wave)+L"   KO "+to_wstring(h.kills)+L"   "+t;}
float slotFlash=0;wstring slotNote;
void chooseMenu(){
 if(slotsOpen){if(focus==SLOTS){focus=slotsOpen==1?1:stage==MENU?5:2;slotsOpen=0;return;}
 if(slotsOpen==1){bool ok=saveSlot(focus);slotNote=ok?L"Сохранено в слот "+to_wstring(focus+1):L"Не удалось сохранить";slotFlash=2.5f;}
 else{SlotHead h;if(!slotHead(focus,h)){slotNote=L"Слот пуст";slotFlash=2;return;}int k=focus;if(!loadSlot(k)){slotNote=L"Файл повреждён";slotFlash=2.5f;}else{slotNote=L"Загружено из слота "+to_wstring(k+1);slotFlash=2.5f;}}
 return;}''')
r(''' if(settingsOpen){if(focus==4){settingsOpen=false;focus=1;}else nudgeVideo(focus,1);return;}
 if(pauseGame&&stage!=MENU&&focus==1){settingsOpen=true;focus=0;return;}
 if(pauseGame&&stage!=MENU&&focus==2){beginMode(MENU);return;}
 if(stage==MENU){if(focus==5)quit=true;''',''' if(settingsOpen){if(focus==4){settingsOpen=false;focus=3;}else nudgeVideo(focus,1);return;}
 if(pauseGame&&stage!=MENU&&focus==1){if(canSave()){slotsOpen=1;focus=0;}else{slotNote=L"Здесь сохранять нельзя";slotFlash=2;}return;}
 if(pauseGame&&stage!=MENU&&focus==2){slotsOpen=2;focus=0;return;}
 if(pauseGame&&stage!=MENU&&focus==3){settingsOpen=true;focus=0;return;}
 if(pauseGame&&stage!=MENU&&focus==4){beginMode(MENU);return;}
 if(stage==MENU&&focus==5){slotsOpen=2;focus=0;return;}
 if(stage==MENU){if(focus==6)quit=true;''')
r(' if(panel()&&settingsOpen&&k==VK_ESCAPE){settingsOpen=false;focus=1;return;}',' if(panel()&&settingsOpen&&k==VK_ESCAPE){settingsOpen=false;focus=3;return;}\n if(panel()&&slotsOpen&&k==VK_ESCAPE){focus=slotsOpen==1?1:stage==MENU?5:2;slotsOpen=0;return;}')
r(' const wchar_t* labels[]={L"01     СТЕНА   /   НОВЫЙ РЕЖИМ",L"02     НАЧАТЬ СЕТ",L"03     ОСМОТР КЛУБА",L"04     ТЕСТ ГРАФИКИ   /   30 с",L"",L"06     ВЫХОД"};',
  ' const wchar_t* labels[]={L"01     СТЕНА   /   НОВЫЙ РЕЖИМ",L"02     НАЧАТЬ СЕТ",L"03     ОСМОТР КЛУБА",L"04     ТЕСТ ГРАФИКИ   /   30 с",L"",L"06     ЗАГРУЗИТЬ ИГРУ",L"07     ВЫХОД"};')
r(''' rect(50,y,445,49,active?cyan:0x242034);txt(70,y+32,settingsOpen?''',''' rect(50,y,slotsOpen?620:445,49,active?cyan:0x242034);txt(70,y+32,slotsOpen?(i==SLOTS?wstring(L"НАЗАД"):slotLabel(i)):settingsOpen?''')
r(''':stage!=MENU&&pauseGame?(i==0?wstring(L"ПРОДОЛЖИТЬ"):i==1?wstring(L"НАСТРОЙКИ"):wstring(L"В МЕНЮ")):''',''':stage!=MENU&&pauseGame?(i==0?wstring(L"ПРОДОЛЖИТЬ"):i==1?wstring(L"СОХРАНИТЬ"):i==2?wstring(L"ЗАГРУЗИТЬ"):i==3?wstring(L"НАСТРОЙКИ"):wstring(L"В МЕНЮ")):''')
# Title line over the slot list, and a short note after save/load.
r(''' txt(50,h-112,physical?''',''' if(slotsOpen)txt(50,menuTop()-18,slotsOpen==1?L"СОХРАНИТЬ   /   выбери слот":L"ЗАГРУЗИТЬ   /   выбери слот",gold,3);
 if(slotFlash>0)txt(520,menuTop()-18,slotNote,cyan,3);
 txt(50,h-112,physical?''')
f.write_text(s,'utf8');print('ok')
