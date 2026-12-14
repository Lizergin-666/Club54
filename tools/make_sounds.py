"""Cut game sounds from Sonniss GDC files (royalty-free, see audio/SOURCES.md).
Download the sources with tools/pick_sonniss.py, then:
  py -3 -I tools/make_sounds.py <folder with downloaded wavs> [more folders]
Writes audio/*.wav: mono, 44.1 kHz, 16-bit, at most 3 s (the engine limit)."""
import sys, glob, subprocess, wave, numpy as np
from pathlib import Path
SR = 44100
OUT = Path(__file__).resolve().parents[1] / 'audio'
# slot file: (source name part, start s, end s, peak)
CUTS = {
    'snap':    ('Pistol_Luger_Shot_X5',        0.00, 0.95, .55),  # pistol
    'drive':   ('AKSD0813 AK-74 spot A close', 0.178, 0.48, .30, 'lowpass=f=7000,bass=g=3:f=110'),  # AK-74, last round of a close burst (0.27)
    'slam':    ('Saiga 12',                    0.10, 1.70, .57),  # shotgun
    'launch':  ('Rocket Launcher - Shot - 04', 0.00, 2.40, .54),  # RPG
    'ion':     ('PM_SFG_VOL1_WEAPON_4_4',      0.00, 0.90, .48),  # plasma
    'flare':   ('flare_shot_explosion_003',    0.00, 2.10, .53),  # flare launcher
    'burst':   ('Realistic Explosion 15',      0.00, 2.36, .97),  # explosion
    'impact0': ('Punch_Spurt Blood',           0.01, 0.50, .62),  # bullet hits flesh
    'impact1': ('GORESplt_Gore',               0.05, 0.60, .58),
    'impact2': ('gore impact blood squirt',    0.11, 0.55, .62),
    'hit':     ('Punch_Spurt Blood',           0.01, 0.30, .50),
    'voice0':  ('Grunt_Pain_Male',             0.03, 0.46, .55),  # guests: pain / death
    'voice1':  ('Scream_Frightened_Male',      0.10, 0.95, .50),
    'voice2':  ('Dying High Grunt',            0.02, 1.40, .52),
    'voice3':  ('Gasp_Quick_Female',           0.03, 0.29, .55),
    'level':   ('Power Up Bright Positive',    0.12, 1.52, .60),
    'choose':  ('Accept Boing Crunch',         0.00, 0.97, .50),
    'pickup':  ('Ting Coins',                  0.07, 1.10, .50),
    'ice':     ('Skill Freeze Whoosh',         0.10, 2.50, .70),
    'sweep':   ('Robot Motor Dark Thump',      0.14, 1.04, .65),  # cleaning machine
    # 0.26: hero footsteps (one boot step each) and zombie growls (played by distance in game)
    'step0':   ('Asphalt_Boot_Walk_Fast_Run',  16.07, 16.30, .45),
    'step1':   ('Asphalt_Boot_Walk_Fast_Run',  16.39, 16.62, .45),
    'step2':   ('Asphalt_Boot_Walk_Fast_Run',  16.68, 16.91, .45),
    'step3':   ('Asphalt_Boot_Walk_Fast_Run',  16.99, 17.22, .45),
    'growl0':  ('Aggressive Zombie 32 C',      0.20, 1.20, .60),
    'growl1':  ('Aggressive Zombie 32 C',      3.16, 4.40, .60),
    'growl2':  ('Aggressive Zombie 32 C',      4.89, 6.30, .60),
    'growl3':  ('Rage Monster 13 B',           0.40, 1.10, .60),
    'growl4':  ('Rage Monster 13 B',           1.56, 3.34, .60),
    'growl5':  ('Aggressive Zombie 02 C',      4.62, 6.24, .60),
    'growl6':  ('ZOMBIE Idle 04',              0.11, 1.12, .60),
    'growl7':  ('ZombieVocalizationsGeneral_003', 18.17, 20.55, .60),
    'growl8':  ('Test Subject 2  12',          0.10, 0.80, .60),
    'growl9':  ('Test Subject 4 05',           0.04, 1.08, .60),
}
files = [p for src in sys.argv[1:] for p in glob.glob(src + '/**/*.wav', recursive=True)]
OUT.mkdir(exist_ok=True)
for slot, (part, a, b, peak, *af) in CUTS.items():
    found = [p for p in files if part in p]
    if not found:
        print(f'{slot:8s} skipped (source not in the given folders)'); continue
    f = found[0]
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f] + (['-af', af[0]] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)[int(a * SR):int(b * SR)].astype(np.float64)
    x -= x.mean()
    n = len(x); fade_in = min(n, int(.003 * SR)); fade_out = min(n, int(max(.04, .25 * (b - a)) * SR))
    x[:fade_in] *= np.linspace(0, 1, fade_in)
    x[-fade_out:] *= np.linspace(1, 0, fade_out) ** 2
    x *= peak / max(1e-6, np.abs(x).max())
    with wave.open(str(OUT / f'{slot}.wav'), 'wb') as w:
        w.setparams((1, 2, SR, 0, 'NONE', 'NONE'))
        w.writeframes((x * 32767).astype('<i2').tobytes())
    print(f'{slot:8s} {n / SR:5.2f}s  <- {Path(f).name}')
