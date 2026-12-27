"""Drain the saved article queue once. Stop fetching on access errors or a pause marker."""
import argparse, subprocess, sys, time
from wiki import ROOT, read

def run(*args):
    print(time.strftime('%Y-%m-%d %H:%M:%S'),*args,flush=True)
    return subprocess.run([sys.executable,'-X','utf8',str(ROOT/'wiki.py'),*args],cwd=ROOT).returncode

def publish():
    for name in ('translate_iro','build','verify','verify_index','verify_data','verify_mcp'):
        if run(name):raise SystemExit('Check failed: '+name)
    for name in ('verify','verify_home','verify_lookup'):
        subprocess.run(['node','tools/verify/'+name+'.cjs'],cwd=ROOT,check=True)
    counts=read('sources/coverage.json')['iro_text']
    print('Verified bilingual',counts['bilingual'],'unique revisions',counts['unique_revisions'],flush=True)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--batch',type=int,default=120)
    cli.add_argument('--publish-first',action='store_true')
    args=cli.parse_args()
    if args.batch<1:cli.error('batch must be positive')
    if args.publish_first:publish()
    def remaining():return len(read('sources/iro-frontier.json')['pages'])
    budget=remaining()
    while budget>0 and remaining() and not (ROOT/'.pause-sync').exists():
        todo=min(args.batch,budget,remaining())
        before=remaining()
        status=run('sync_articles','--limit',str(todo))
        budget-=todo
        if remaining()<before:publish()
        print('Remaining',remaining(),flush=True)
        if status:raise SystemExit(status)
        if remaining()>=before:break
    print('Queue finished, unresolved',remaining(),flush=True)

if __name__=='__main__':main()
