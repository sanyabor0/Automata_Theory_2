"""Generate and independently test two deterministic two-tape TMs, variant 12."""
from pathlib import Path
import xml.etree.ElementTree as ET
import itertools, json
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
B=""
N=("~","~","S")
def t(read,write=None,move="S"):
    return (read,read if write is None else write,move)
class Machine:
    def __init__(self,states,final):
        self.states=states; self.final=final; self.transitions=[]
    def add(self,a,b,tape1,tape2):
        self.transitions.append((a,b,tape1,tape2))
    def export(self,name):
        root=ET.Element("structure")
        ET.SubElement(root,"type").text="turing"
        ET.SubElement(root,"tapes").text="2"
        aut=ET.SubElement(root,"automaton")
        for i,(x,y) in enumerate(self.states):
            s=ET.SubElement(aut,"state",id=str(i),name="q"+str(i))
            ET.SubElement(s,"x").text=str(float(x))
            ET.SubElement(s,"y").text=str(float(y))
            if i==0: ET.SubElement(s,"initial")
            if i==self.final: ET.SubElement(s,"final")
        for a,b,*acts in self.transitions:
            e=ET.SubElement(aut,"transition")
            ET.SubElement(e,"from").text=str(a)
            ET.SubElement(e,"to").text=str(b)
            for i,act in enumerate(acts,1):
                for tag,v in zip(("read","write","move"),act):
                    el=ET.SubElement(e,tag,tape=str(i));el.text=v or None
        ET.indent(root,space="  ")
        ET.ElementTree(root).write(ROOT/name,encoding="utf-8",xml_declaration=True)
    def run(self,s,limit=10000):
        trans=defaultdict(list)
        for a,b,t1,t2 in self.transitions: trans[a].append((b,t1,t2))
        tape=[defaultdict(str,enumerate(s)),defaultdict(str)]
        p=[0,0]; q=0; steps=0; trace=[]
        def content(t):
            keys=[i for i,v in t.items() if v]
            return "".join(t[i] or "□" for i in range(min(keys),max(keys)+1)) if keys else ""
        while steps<limit:
            trace.append((steps,q,[content(x) for x in tape],p[:]))
            if q==self.final: return True,trace
            r=[tape[i][p[i]] for i in range(2)]
            match=[tr for tr in trans[q] if all(a[0]=="~" or a[0]==r[i] for i,a in enumerate(tr[1:]))]
            if not match: return False,trace
            assert len(match)==1,(q,r,match)
            q,*acts=match[0]
            for i,a in enumerate(acts):
                if a[1]!="~": tape[i][p[i]]=a[1]
                p[i]+={"R":1,"L":-1,"S":0}[a[2]]
            steps+=1
        raise RuntimeError("limit")
# Recognizer: triple count, rewind, copy w, compare w, compare w^R
rec=Machine([(115,150),(350,150),(640,150),(490,355),(910,355),
             (1240,355),(990,555),(765,555),(540,555),(315,555),(90,555)],10)
for c in "ab":
    rec.add(0,1,t(c,move="R"),t(B))
    rec.add(1,2,t(c,move="R"),t(B))
    rec.add(2,3,t(c,move="R"),t(B,"1","R"))
    rec.add(3,1,t(c,move="R"),t(B))
rec.add(3,4,t(B,move="L"),t(B,move="L"))
for c in "ab": rec.add(4,4,t(c,move="L"),N)
rec.add(4,5,t(B,move="R"),N)
rec.add(5,5,N,t("1",move="L"))
rec.add(5,6,N,t(B,move="R"))
for c in "ab": rec.add(6,6,t(c,move="R"),t("1",c,"R"))
rec.add(6,7,N,t(B,move="L"))
for c in "ab": rec.add(7,7,N,t(c,move="L"))
rec.add(7,8,N,t(B,move="R"))
for c in "ab": rec.add(8,8,t(c,move="R"),t(c,move="R"))
rec.add(8,9,N,t(B,move="L"))
for c in "ab": rec.add(9,9,t(c,move="R"),t(c,move="L"))
rec.add(9,10,t(B),t(B))
# Calculator: tape 1 input and output, tape 2 sign. Residue states q3..q7 = r0..r4.
# Erase processed input; write answer from right to left into blank cells.
mod=Machine([(900,80),(1500,250),(900,250), (900,450),(340,650),(480,1190),
             (1370,1190),(1500,650), (810,925),(1130,925),(1260,690),(700,690)],11)
mod.add(0,4,t("1",B,"R"),t(B,"+"))
mod.add(0,1,t("-",B,"R"),t(B,"-"))
mod.add(0,2,t("0",B,"R"),t(B))
mod.add(1,7,t("1",B,"R"),t("-"))
mod.add(2,3,t(B),t(B,"+"))
for r in range(5):
    q=3+r
    mod.add(q,3+(r+1)%5,t("1",B,"R"),t("+"))
    mod.add(q,3+(r-1)%5,t("1",B,"R"),t("-"))
    if r==0: mod.add(q,11,t(B,"0"),t("~",B))
    elif r==1: mod.add(q,11,t(B,"1"),t("~",B))
    else: mod.add(q,6+r,t(B,"1","L"),t("~",B)) # q8..q10, r2..4
# q8 writes last 1, q9/q10 write one then move left
mod.add(8,11,t(B,"1"),t(B))
mod.add(9,8,t(B,"1","L"),t(B))
mod.add(10,9,t(B,"1","L"),t(B))
def encode(x): return "0" if x==0 else ("-" if x<0 else "")+"1"*abs(x)
def check():
    count=0
    for n in range(13):
        for chars in itertools.product("ab",repeat=n):
            s="".join(chars); k=n//3; w=s[:k]
            expected=bool(k and n%3==0 and s==w+w+w[::-1])
            actual,_=rec.run(s)
            assert actual==expected,(s,expected,actual)
            count+=1
    for x in range(-100,101):
        accepted,trace=mod.run(encode(x))
        assert accepted and trace[-1][2]==[encode(x%5),""],(x,trace[-1])
    for s in ["", "-", "00", "-0", "0"+"1", "1-1", "11a", "1+1"]:
        assert not mod.run(s)[0],s
    print(f"Recognizer: {count} words of lengths 0–12; calculator: 201 integers -100..100; all correct.")
    cases={"rec":["aaa","bbb","ababba","baabba","abaabaaba","", "ab","ababab","aabbaa"],
           "mod":[0,1,4,5,7,12,-1,-5,-7,-13]}
    results={}
    for name,inputs in cases.items():
        results[name]=[]
        for val in inputs:
            inp=val if name=="rec" else encode(val)
            ok,trace=(rec if name=="rec" else mod).run(inp)
            results[name].append({"value":val,"input":inp,"accepted":ok,"steps":len(trace)-1,
                                  "output":trace[-1][2],"trace":trace})
    (ROOT/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=="__main__":
    rec.export("Variant12_TM_recognizer.jff")
    mod.export("Variant12_TM_mod5.jff")
    check()
