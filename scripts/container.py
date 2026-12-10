import os,sys
if len(sys.argv)>1 and sys.argv[1]!="stage":
    print("This stage supports only the stage command; wait for D2.",file=sys.stderr)
    sys.exit(2)
os.execv(sys.executable,[sys.executable,"scripts/stage_check.py",*sys.argv[2:]])
