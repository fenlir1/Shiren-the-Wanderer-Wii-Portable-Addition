# Porting PSP extra dungeons (EXPSP1-6) to Wii — RE notes

PSP addresses are EBOOT vaddrs (file = vaddr+0xc0). Wii addresses are main.dol VAs.

## Data side
- dungeon.ini (PSP en_x): d048 EXPSP1 (replaces Wii COMBAT), d049 RELEASE2 unchanged, d050-d054 EXPSP2-6, d055 '-'.
  xt113-142 / wt113-142 / st098-127 rows for EXPSP (RAND4..7 models; rd025a/b, rd026a/b, rd027a/b first 5 floors).
  Wii parser caps: 0x54 dungeon rows (rec 0x54 bytes), 0x90 xt rows -> PSP content fits.
- Floor tables barara_48, 50-54 already in wii_mod.
- text.ini: PlaceName.EXPSP1..6 (Kokoha Shiren / Kokodemo Shiren / Sokoha Asuka / Sokodemo Asuka / Mukouha Sensei / Mukoudemo Sensei).
- script_map.ini + rd_other.fsb: @DUNGEON_EXPSPn.MapIn/MapStart/MapOut (MapStart = GotoNextMap(@WORLDMAP_JUMP), MapOut = light settings).
- Map models to check exist on Wii: rd025b, rd027b (rd025a, rd026a/b, rd027a used already).

## Map table (code data)
- PSP 0x38a5f0 (12-byte recs: name*, place*, u16, u16), 150 recs; Wii file 0x3a5f04 (VA 0x803a9e04?) 145 recs.
  Rec 80: COMBAT -> EXPSP1. Recs 145-149 appended: EXPSP2-6. ARENA u16 param differs (0x59 Wii vs 0x64 PSP), ARENA_S too.
  Wii table only referenced from 0x8016e8d4/0x8016e908/0x8016e924 (refs 0x803aa1a0/a4).

## PSP code sites with EXPSP logic
1. 0xf9ce8: strncmp(mapname,"DUNGEON_EXPSP",13) in big map-load function, then checks obj+0x539/0x53a.
2. 0xfb1a0-0xfb2b8: compares map name with EXPSP1..6 (Dw_HEROSET/Dw_KASA area) in map-load function.
3. 0x149b30-0x149bd0 (+0x149fec.., 0x14af98..): dungeon-entry hero selection (DgEnter / HeroMenu.SelectHero):
   EXPSP1/2 -> Shiren only, 3/4 -> Asuka, 5/6 -> Sensei.
4. 0x234aa0: rescue dungeon list (Wii equivalent list at Wii file 0x3b50cc: DOKODEMO,NIKU,THOUSAND,LAST,SD005E,SD001E). PSP adds EXPSP1-6 with hero-flag checks.
5. 0x165200: switch on current map index (0x176d0c) with cases 0x91..0x95.
6. 0x14df00..0x14dfc0: something keyed on dungeon ids 0x32..0x35.
- Entry point (how player reaches EXPSP from the world map) NOT FOUND yet.

## Entry point FOUND: world-map Portal (Dokodemo) menu list
- PSP 0x234aa0 builds the Portal jump list: DOKODEMO, EXPSP1-6, NIKU, THOUSAND, LAST, SD005E, SD001E.
  EXPSP entries shown with fixed max floor 30 when the hero flag is set (EXPSP1/2 Dw_SHIREN, 3/4 Dw_ASKA, 5/6 Dw_SENSEI).
- Wii equivalent: 0x801b6f44(r3=this, r4=?, r5=outbuf). Name list copied (7 words) from 0x803b8fcc to stack r1+0x18, iterated by r31.
  Per name: strncpy -> r1+0x38; id=0x8011ba80(name); skip if id==*(this->0x20)+0x408;
  if name==DUNGEON_DOKODEMO -> Dw_DS ? 0x8009347c() : 0; else value = var 'Dl'[id] (0x800394a8(varstore,-0x6310(r13), "Dl", id, 0)).
  value>0 -> entry (0x54 bytes) appended to outbuf. Strings: r24=0x803b9170 base (+0xda2 DOKODEMO, +0xdb3 Dw_DS, +0x516 Dl, +0xdb9 fmt, +0xdc4 fmt).
- Callers: 0x801b6360 (count only, r5=0) and 0x801b6dcc (outbuf r1+0xd8, size 0x348 = 10 recs incl. terminator!). Need bigger buffer for 12+1 entries.
- Wii var getters: 0x80039384(store,name,0)->u16 ; 0x800394a8(store,name,index,0) array var. store = lwz -0x6310(r13).

## Wii map table
- Base 0x803a9e00, rec {s16 id, s16 param, char* name, char* place}, terminated by id 0x3e7. id == index+1.
  Lookup funcs 0x8011b914.. 0x8011bb40 use lis -0x7fc5 / addi -0x6200 pairs (sites: 8011b924/28, 8011b960/64, 8011b9e8/ec,
  8011ba24/28, 8011ba90/94, 8011bacc/d0, 8011bb10/18, 8011bb2c/30, 8011bb50/5c, maybe more past 8011bb5c).
- Plan: relocate to low mem 0x80002000 with EXPSP1 (rec 80, id 0x51) + EXPSP2-6 (ids 0x92-0x96) appended.

## Low-memory plan (0x80001800-0x80003000; 0x80001800-0x800018ff left alone)
0x80001900 portal list buffer (0x540) | 0x80002000 map table (0x720) | 0x80002740 strings | 0x80002840 hook code | 0x80002C00 attack-speed cave

## CORRECTION: real entry = hero-menu "Dokodemo" submenu (PSP 0x14aa20)
- PSP: HeroMenu.Dokodemo opens a 7-item submenu: Portal dungeon + Kokoha Shiren, Sokoha Asuka, Mukouha Sensei,
  Kokodemo Shiren, Sokodemo Asuka, Mukoudemo Sensei (shown per Dw_SHIREN/Dw_ASKA/Dw_SENSEI), then GotoNextMap("DUNGEON_%s").
- 0x801b6f44 list (DOKODEMO,NIKU,...) is probably the Rescue dungeon list -> optional (WFC dead), skip.
- Wii Dokodemo path: 0x800e4358 (menu choice r24==3): text PlaceMapInMessage, OpenDungeonInfo 0x8016f81c(-0x60a0(r13), r1+0x1a0 name),
  question 0x8002e8f4(text,r17,1,1,0,2)==1 -> sprintf(obj+0x80,"DUNGEON_%s"(r28+0x1f3),"DOKODEMO"(r28+0x1fe)) -> 0x800e7078 DgEnter check.
  r28 = 0x803a6f64 pool.
- Wii DgEnter 0x800e7078(name,...): r27/r26/r25 = Shiren/Asuka/Sensei allowed, r23 = SF_CLEAR_IZANAMI; SD001F check at 0x800e7234-0x800e7250.
  Hook at 0x800e7254 (cmpwi r17,0): if strncmp(name,"DUNGEON_EXPSP",13)==0 -> r23=0, only hero (digit-1)/2 allowed.
  strncmp = 0x802ce9f8, strlen = 0x802c6ef0, strcmp = 0x802ce8dc, strncpy = 0x802ce820.
- Fallback entry idea: script choice (OpenDungeonInfo / Question / CheckDungeonEnter / GotoNextMap) e.g. in to003 tsuzura.
