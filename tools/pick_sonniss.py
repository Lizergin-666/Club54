"""Download chosen files from Sonniss GDC torrents (file priorities, nothing else).
py -3 -I pick_sonniss.py TORRENT_DIR OUT_DIR [WANT.json]"""
import libtorrent as lt, sys, time, glob, os, warnings
warnings.filterwarnings('ignore')
WANT = {
 'pistol':  'WoWW2_Wep_Pistol_Luger_Shot_X5',
 'ak':      'AK47_catacombs_burst_blanks_in_front_of_gun',
 'shotgun': 'Saiga 12 Cal.12 DESIGNED Single Shot Core Long',
 'rpg':     'Steampunk Weapons - Rocket Launcher - Shot - 04',
 'plasma':  'PM_SFG_VOL1_WEAPON_4_4_GUN_GUNSHOT_FUTURISTIC',
 'flare':   'steampunk_weapon_flare_shot_explosion_003',
 'boom':    'EXPLReal_Medium Realistic Explosion 15',
 'hit0':    'flesh guts gore impact blood squirt wet - medium - 104',
 'hit1':    'GORESplt_Gore Designed Transient Heavy Impact Smash 01',
 'hit2':    'Punch_Spurt Blood_Fienup_001',
 'pain0':   'Grunt_Pain_Male_BB_10',
 'pain1':   'Scream_Frightened_Male_BB_07',
 'pain2':   'Pain Vocal Female Dying High Grunt',
 'pain3':   'Gasp_Quick_Female_KB_04',
 'level':   'Power Up Bright Positive Successful Light Saturation Crash Shimmer 05',
 'choose':  'Accept Boing Crunch',
 'pickup':  'Ting Coins',
 'ice':     'ICEBrk_Skill Freeze Whoosh Break Impact',
 'sweep':   'ROBTMvmt_Tower Deploy Hitech Robot Motor',
 'license26': 'License - GDC Game Audio.pdf',
}
tdir, out = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3:
    import json; WANT = json.load(open(sys.argv[3], encoding='utf8'))
os.makedirs(out, exist_ok=True)
ses = lt.session({'listen_interfaces': '0.0.0.0:6891', 'enable_dht': True})
handles, found = [], {}
for tp in sorted(glob.glob(os.path.join(tdir, '*.torrent'))):
    ti = lt.torrent_info(tp); fs = ti.files()
    pri = [0] * fs.num_files(); hit = False
    for i in range(fs.num_files()):
        path = fs.file_path(i)
        for k, w in WANT.items():
            if w in path and k not in found:
                found[k] = (tp, path); pri[i] = 7; hit = True
    if hit:
        h = ses.add_torrent({'ti': ti, 'save_path': out, 'file_priorities': pri})
        handles.append((h, pri, fs))
print('found', len(found), 'of', len(WANT), 'missing', [k for k in WANT if k not in found])
t0 = time.time()
while time.time() - t0 < 1500:
    done = True; tot = 0; have = 0
    for h, pri, fs in handles:
        prog = h.file_progress()
        for i, p in enumerate(pri):
            if p: tot += fs.file_size(i); have += prog[i]; done &= prog[i] == fs.file_size(i)
    s = sum(h.status().num_peers for h, _, _ in handles)
    print(f'{time.time()-t0:5.0f}s {have/2**20:7.1f}/{tot/2**20:.1f} MB peers {s}', flush=True)
    if done: break
    time.sleep(10)
for k, (tp, path) in found.items():
    print(k, '|', path)
