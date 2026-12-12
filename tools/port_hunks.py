import sys,re
patch,target=sys.argv[1],sys.argv[2]; dry='--dry' in sys.argv
t=open(target).read(); lines=open(patch).read().split('\n')
hunks=[];cur=None
for l in lines:
    if l.startswith('@@'): cur=[];hunks.append((l,cur));continue
    if cur is None or l.startswith('diff ') : 
        if l.startswith('diff '): cur=None
        continue
    if l and l[0] in ' +-': cur.append(l)
ok=0
for h,body in hunks:
    old='\n'.join(x[1:] for x in body if x[0] in ' -'); new='\n'.join(x[1:] for x in body if x[0] in ' +')
    n=t.count(old)
    if n==1: t=t.replace(old,new); ok+=1; print('OK  ',h[:60]); continue
    # core only: trim context to minimal
    core_old='\n'.join(x[1:] for x in body if x[0]=='-'); core_new='\n'.join(x[1:] for x in body if x[0]=='+')
    if core_old and t.count(core_old)==1: t=t.replace(core_old,core_new); ok+=1; print('CORE',h[:60]); continue
    print('FAIL',h[:60],'full',n,'core',t.count(core_old) if core_old else '-')
print(ok,'/',len(hunks))
if not dry: open(target,'w').write(t)
