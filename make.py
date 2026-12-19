"""Build Shiren the Wanderer (Wii) Portable Addition from your own game files.

    python make.py all           extract + mod + riivolution + iso
    python make.py extract       check the inputs and unpack what the build reads into work/
    python make.py mod           make the changed Wii files in work/wii_mod/ (+ the six new banners)
    python make.py riivolution   write out/riivolution/shiren3psp.xml and out/shiren3psp/ (the Riivolution patch)
    python make.py iso           write out/Shiren the Wanderer (Wii) Portable Addition.iso (needs wit) and check its MD5

Inputs (see README.md): input/jp.iso and the extracted US Wii disc in input/wii_disc/
"""
import hashlib, mmap, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(ROOT, 'tools')
sys.path.insert(0, TOOLS)
from paths import W, JP_ISO, WII_DISC, WII_DIR, DOL, OUT

OUT_ISO = os.path.join(OUT, 'Shiren the Wanderer (Wii) Portable Addition.iso')
RELEASE = os.path.join(OUT, 'shiren3psp')   # Riivolution payload folder

MD5 = {
    'jp_cpk':   '198064c2da150d9bf12d615c53485a3c',  # PSP_GAME/USRDIR/F4_DATA.cpk of the JP PSP ISO (ULJS00239)
    'main_dol': '3f98e1fb89908b859dd62873e62db766',  # US Wii (RFSE) DATA/sys/main.dol
    'body':     '735a7513c410c2e733fd23a8ec3dd637',  # US Wii DATA/files/body.dat
    'direntry': '34a5988e49b6b81c41ac64d2d8f67a5a',  # US Wii DATA/files/direntry.dat
    'out_iso':  'dfadbdb53019e4be792d7d1145f9a813',  # result
}

# Files read from the Wii data archive (body.dat).
WII_FILES = ['text.ini', 'script_map.ini', 'rd_other.fsb', 'monster.ini', 'param.ini', 'dungeon.ini', 'item.ini']
# PSP floor tables (barara) copied to the Wii, converted to big-endian. These are the ones whose PSP
# version differs from the Wii's (plus barara_38, which converts to the Wii's own bytes).
BARARA = [0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 14, 15, 16, 17, 18, 19, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32,
          36, 38, 43, 44, 47, 48, 50, 51, 52, 53, 54]
# Fast Mode takes over the "Pick-up Animation" option: new label, On/Off swapped (off = stock game).
TEXT_EDITS = [(b'GameOption.PickupMotion =Pick-up Animation|', b'GameOption.PickupMotion =Fast Mode|'),
              (b'GameOption.PickupMotionOn    =On\r\n', b'GameOption.PickupMotionOn    =Off\r\n'),
              (b'GameOption.PickupMotionOff   =Off\r\n', b'GameOption.PickupMotionOff   =On\r\n')]


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''):
            h.update(b)
    return h.hexdigest()


def check(path, key):
    if not os.path.exists(path):
        sys.exit('missing: %s (see README.md, "What you need")' % os.path.relpath(path, ROOT))
    got = md5(path)
    if got == MD5[key]:
        print('  ok  ', os.path.relpath(path, ROOT))
    else:
        print('  MD5 MISMATCH', os.path.relpath(path, ROOT), got, 'expected', MD5[key])
        if not os.environ.get('SHIREN_NOCHECK'):
            sys.exit('wrong input file; the build would not match. Set SHIREN_NOCHECK=1 to try anyway.')


def run(*args):
    print('>', ' '.join(args))
    subprocess.check_call([sys.executable] + list(args), cwd=ROOT)


def wii_reader():
    import wiiat3p as A
    e = A.entries(os.path.join(WII_DIR, 'direntry.dat')); offs = sorted(set(v for n, v in e)); ent = {}
    for n, v in e:
        ent.setdefault(n, v)
    f = open(os.path.join(WII_DIR, 'body.dat'), 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    def get(n):
        v = ent[n]; slot = offs[offs.index(v) + 1] - v
        return A.decompress_stream(m[v:v + slot])[0]
    return get


def extract():
    print('checking inputs')
    check(DOL, 'main_dol')
    check(os.path.join(WII_DIR, 'body.dat'), 'body')
    check(os.path.join(WII_DIR, 'direntry.dat'), 'direntry')
    if not os.path.exists(JP_ISO):
        sys.exit('missing: input/jp.iso')
    import cpkx
    for d in ('jpfiles', 'jp_x', 'wii_x', 'expsp'):
        shutil.rmtree(os.path.join(W, d), ignore_errors=True)
    run('tools/isoget.py', JP_ISO, os.path.join(W, 'jpfiles'), 'PSP_GAME/USRDIR/F4_DATA.cpk')
    check(os.path.join(W, 'jpfiles', 'F4_DATA.cpk'), 'jp_cpk')
    print('unpacking PSP floor tables and ini files')
    cpkx.extract(os.path.join(W, 'jpfiles', 'F4_DATA.cpk'), os.path.join(W, 'jp_x'), ['barara/', '.ini'])
    os.remove(os.path.join(W, 'jpfiles', 'F4_DATA.cpk'))
    print('unpacking Wii files from body.dat')
    get = wii_reader()
    os.makedirs(os.path.join(W, 'wii_x')); os.makedirs(os.path.join(W, 'expsp'))
    for n in WII_FILES:
        open(os.path.join(W, 'wii_x', n), 'wb').write(get(n))
    for n in ('text.ini', 'script_map.ini', 'rd_other.fsb'):
        shutil.copy(os.path.join(W, 'wii_x', n), os.path.join(W, 'expsp', n))


def mod():
    mod_dir = os.path.join(W, 'wii_mod')
    shutil.rmtree(mod_dir, ignore_errors=True); os.makedirs(mod_dir)
    # 1. PSP balance changes (bosses, a few monsters/items/prices, one dungeon row)
    run('tools/wiiport.py')
    shutil.move(os.path.join(mod_dir, 'dungeon.ini'), os.path.join(W, 'expsp', 'dungeon_base.ini'))
    # 2. the six PSP-only dungeons: dungeon.ini rows, place names, map scripts
    run('tools/expsp_ini.py')
    run('tools/expsp_data.py')
    # 3. Fast Mode menu text
    p = os.path.join(mod_dir, 'text.ini'); t = open(p, 'rb').read()
    for a, b in TEXT_EDITS:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    open(p, 'wb').write(t)
    # 4. PSP floor tables
    import barara
    for k in BARARA:
        n = 'barara_%02d.bin' % k
        open(os.path.join(mod_dir, n), 'wb').write(barara.convert(open(os.path.join(W, 'jp_x', 'barara', n), 'rb').read()))
    # 5. floor banners for the six new dungeons, in the Wii banner font
    import mkbanner_wiifont, bannertex
    from PIL import Image
    shutil.rmtree(os.path.join(W, 'pspban'), ignore_errors=True)
    mkbanner_wiifont.main()
    tmpl = wii_reader()('banner_53.tex')
    bdir = os.path.join(W, 'expsp', 'banner')
    for k in range(100, 106):
        im = Image.open(os.path.join(W, 'pspban', 'banner_%d.png' % k)).convert('RGBA')
        open(os.path.join(bdir, 'banner_%d.tex' % k), 'wb').write(bannertex.enc(tmpl, im))
    print('wii_mod:', len(os.listdir(mod_dir)), 'files')


def riivolution():
    for d in ('shiren3psp', 'riivolution'):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    run('tools/wiibuild.py', OUT)
    print('Riivolution patch in', os.path.relpath(OUT, ROOT), '(riivolution/ and shiren3psp/)')


def iso():
    wit = os.environ.get('SHIREN_WIT') or shutil.which('wit')
    if not wit:
        sys.exit('wit not found: install Wiimms ISO Tools and put wit on PATH, or set SHIREN_WIT')
    ext = os.path.join(W, 'extracted')
    shutil.rmtree(ext, ignore_errors=True)
    run('tools/wiiapply.py', ext)          # copy of the disc + patched main.dol + Riivolution files applied
    if os.path.exists(OUT_ISO):
        os.remove(OUT_ISO)
    subprocess.check_call([wit, 'copy', os.path.join(ext, 'DATA'), OUT_ISO, '--iso'])
    reg = open(os.path.join(WII_DISC, 'DATA', 'disc', 'region.bin'), 'rb').read()
    with open(OUT_ISO, 'r+b') as f:      # wit leaves the region block blank; restore the disc's own
        f.seek(0x4E000); f.write(reg)
    shutil.rmtree(ext)
    got = md5(OUT_ISO)
    if got == MD5['out_iso']:
        print('ISO matches the released build:', got)
    else:
        print('ISO MD5 is', got, '(released build is %s). Expected if you changed something.' % MD5['out_iso'])


STEPS = {'extract': extract, 'mod': mod, 'riivolution': riivolution, 'iso': iso}

if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if arg == 'all':
        for s in ('extract', 'mod', 'riivolution', 'iso'):
            STEPS[s]()
    elif arg in STEPS:
        STEPS[arg]()
    else:
        sys.exit(__doc__)
