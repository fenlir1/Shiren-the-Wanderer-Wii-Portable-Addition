"""Shared locations. Everything generated or extracted goes under work/ (git-ignored).
Override with the SHIREN_WORK environment variable."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W=os.environ.get('SHIREN_WORK') or os.path.join(ROOT,'work')
# The Japanese PSP ISO (ULJS00239). Only its F4_DATA.cpk is read (floor tables and ini rows).
JP_ISO=os.path.join(ROOT,'input','jp.iso')
# The US Wii disc (RFSE), extracted: input/wii_disc/DATA/{sys,files,disc,...}
WII_DISC=os.path.join(ROOT,'input','wii_disc')
WII_DIR=os.path.join(WII_DISC,'DATA','files')
DOL=os.path.join(WII_DISC,'DATA','sys','main.dol')
OUT=os.path.join(ROOT,'out')
