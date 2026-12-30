from pathlib import Path
import xml.etree.ElementTree as ET
from collections import defaultdict,deque
from itertools import combinations
p=Path(__file__).parent
roman={
'N':['lL','xX','vH','iI'],
'L':['xZ','U'],
'Z':['xY','U'],
'X':['lU','xY','U'],
'Y':['xU','U'],
'U':['vH','iI',''],
'I':['v','x','iJ',''],
'J':['i',''],
'H':['iK',''],
'K':['iJ',''],
}
# v may be followed by up to three i, i by up to two i or v/x.
ll={'S':['V=E'],'E':['FR'],'R':['+FR','-FR','*FR','/FR',''],'F':['+F','-F','P'],'P':['V','N','(E)'],'V':list('abcd'),**roman}
slr={'S':['S;A','A'],'A':['V=E'],'E':['E+F','E-F','E*F','E/F','F'],'F':['+F','-F','P'],'P':['V','N','D','(E)'],'V':list('abcd'),'D':['DB','B'],'B':list('0123456789'),**roman}
rd={'S':['ET'],'T':[';ET',''],'E':['nA','FR'],'A':['=E','R'],'F':['+P','-P','r','d','(E)'],'P':['+P','-P','n','r','d','(E)'],'R':['+PR','-PR','*PR','/PR','']}
def write_jff(g,name):
    root=ET.Element('structure');ET.SubElement(root,'type').text='grammar'
    for a, rhs in g.items():
        for b in rhs:
            pr=ET.SubElement(root,'production');ET.SubElement(pr,'left').text=a;ET.SubElement(pr,'right').text=b
    ET.indent(root);ET.ElementTree(root).write(p/name,encoding='utf-8',xml_declaration=True)
def analyze(g):
    nt=set(g); first={x:set() for x in nt}; follow={x:set() for x in nt}
    def fs(s):
        out=set()
        for c in s:
            f=first[c] if c in nt else {c}
            out|=f-{''}
            if '' not in f:break
        else:out.add('')
        return out
    while True:
        old={x:f.copy() for x,f in first.items()}
        for a,rs in g.items():
            for r in rs:first[a]|=fs(r)
        if old==first:break
    follow['S'].add('$')
    while True:
        old={x:f.copy() for x,f in follow.items()}
        for a,rs in g.items():
            for r in rs:
                for i,c in enumerate(r):
                    if c in nt:
                        f=fs(r[i+1:]);follow[c]|=f-{''}
                        if '' in f:follow[c]|=follow[a]
        if old==follow:break
    sel={(a,r):fs(r)-{''}|(follow[a] if '' in fs(r) else set()) for a,rs in g.items() for r in rs}
    return first,follow,sel
def ll_table(g):
    f,fol,sel=analyze(g);table={}
    for (a,r),ss in sel.items():
        for t in ss:
            assert (a,t) not in table,(a,t,r,table.get((a,t)))
            table[a,t]=r
    return table
def lr_table(g):
    f,fol,sel=analyze(g)
    rules=[("S'",'S')]+[(a,r) for a,rs in g.items() for r in rs]
    by=defaultdict(list)
    for i,(a,r) in enumerate(rules):by[a].append(i)
    def close(items):
        result=set(items)
        while True:
            add={(j,0) for i,k in result for j in by.get(rules[i][1][k:k+1],[])}
            if add<=result:return frozenset(result)
            result|=add
    sets=[close([(0,0)])];trans={}
    for n,I in enumerate(sets):
        for c in sorted({rules[i][1][k] for i,k in I if k<len(rules[i][1])}):
            nxt=close([(i,k+1) for i,k in I if rules[i][1][k:k+1]==c])
            if nxt not in sets:sets.append(nxt)
            trans[n,c]=sets.index(nxt)
    action={};goto={}
    def put(key,val):
        assert key not in action or action[key]==val,(key,action[key],val)
        action[key]=val
    for (n,c),to in trans.items():
        if c in g:goto[n,c]=to
        else:put((n,c),'s'+str(to))
    for n,I in enumerate(sets):
        for i,k in I:
            a,r=rules[i]
            if k==len(r):
                if i==0:put((n,'$'),'acc')
                else:
                    for c in fol[a]:put((n,c),'r'+str(i))
    return rules,sets,trans,action,goto
def ll_accept(g,s):
    t=ll_table(g);st=['$','S'];s=s+'$';i=0
    while st:
        c=st.pop();a=s[i]
        if c in g:
            if (c,a) not in t:return False
            st.extend(reversed(t[c,a]))
        elif c==a:i+=1
        else:return False
    return i==len(s)
def slr_accept(s):
    rules,sets,trans,act,go=lr_table(slr);st=[0];s+='$';i=0
    while True:
        a=act.get((st[-1],s[i]),'')
        if a=='acc':return True
        if not a:return False
        if a[0]=='s':st.append(int(a[1:]));i+=1
        else:
            A,r=rules[int(a[1:])]
            if r:del st[-len(r):]
            st.append(go[st[-1],A])
ll_tests=[('a=ix',True),('b=-(x+c)*v',True),('c=lxxxix+-a',True),('d=+b/xl',True),('a=iiii',False),('a=(b+x',False)]
slr_tests=[('a=ix;b=42',True),('b=-(x+c)*v',True),('c=42+d;a=xl',True),('d=+b/10',True),('a=iiii;b=2',False),('a=2;;b=v',False)]
if __name__=='__main__':
    write_jff(ll,'Variant12_LL1.jff');write_jff(slr,'Variant12_SLR1.jff')
    print('LL cells',len(ll_table(ll)),'RD cells',len(ll_table(rd)))
    r,sets,t,a,g=lr_table(slr);print('SLR',len(r),'rules',len(sets),'states',len(a),'actions')
    for s,expected in ll_tests:assert ll_accept(ll,s)==expected,(s,expected)
    for s,expected in slr_tests:assert slr_accept(s)==expected,(s,expected)
    print('Tests passed')
