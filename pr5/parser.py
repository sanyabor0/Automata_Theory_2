"""Recursive-descent recognizer, practical work 5, variant 12."""
import argparse
import re
from dataclasses import dataclass
from pathlib import Path

ROMAN = re.compile(r"(?:xl|l?x{0,3})(?:ix|iv|v?i{0,3})\Z")
OPS = "+-*/"
# Roman-only words are reserved, including malformed ones. Identifiers are
# one/two lowercase letters, except words made exclusively of Roman letters.
@dataclass
class Token:
    kind: str
    text: str
    pos: int

def tokenize(text, offset=0):
    out=[]
    errors=[]
    i=0
    while i<len(text):
        c=text[i]
        if c.isspace():
            i+=1
            continue
        if c in OPS+"=()":
            out.append(Token(c,c,offset+i));i+=1
            continue
        if '0'<=c<='9':
            m=re.match(r"[0-9]+",text[i:]);w=m.group()
            out.append(Token("d",w,offset+i));i+=len(w)
            continue
        if 'a'<=c<='z':
            m=re.match(r"[a-z]+",text[i:]);w=m.group()
            if all(ch in "lxvi" for ch in w):
                if ROMAN.fullmatch(w):
                    out.append(Token("r",w,offset+i))
                else:errors.append(f"позиция {offset+i+1}: неверное римское число {w!r}")
            elif len(w)<=2:
                out.append(Token("n",w,offset+i))
            else:errors.append(f"позиция {offset+i+1}: имя длиннее двух символов {w!r}")
            i+=len(w)
            continue
        errors.append(f"позиция {offset+i+1}: неизвестный символ {c!r}");i+=1
    out.append(Token("$","",offset+len(text)))
    return out,errors

class ParseError(Exception): pass
class Parser:
    def __init__(self,tokens):
        self.tokens=tokens;self.i=0
    @property
    def tok(self):return self.tokens[self.i]
    def take(self,k):
        if self.tok.kind==k:
            self.i+=1;return True
        return False
    def expect(self,k):
        if not self.take(k):self.error(f"ожидалось {k!r}")
    def error(self,what):
        t=self.tok
        raise ParseError(f"позиция {t.pos+1}: {what}; получено {t.text!r}" if t.kind!="$" else f"позиция {t.pos+1}: {what}; конец выражения")
    def expression(self):
        # E → nA | FR; A → =E | R
        if self.take("n"):
            if self.take("="):
                self.expression();return
        else:self.non_name()
        self.rest()
    def non_name(self):
        # F → +P | -P | r | d | (E)
        if self.take("+") or self.take("-"):self.primary()
        elif self.take("r") or self.take("d"):return
        elif self.take("("):self.expression();self.expect(")")
        else:self.error("ожидался операнд или унарный знак")
    def primary(self):
        # P → +P | -P | n | r | d | (E)
        if not self.take("n"):self.non_name()
    def rest(self):
        # R → +PR | -PR | *PR | /PR | ε
        while self.tok.kind in OPS and self.tok.kind!="$":
            self.i+=1;self.primary()
    def parse(self):
        self.expression();self.expect("$")

def recognize(text):
    """Panic-mode recovery: synchronize at ';' and parse the next expression."""
    errors=[];offset=0
    parts=text.split(";")
    for number,part in enumerate(parts,1):
        tokens,lex=tokenize(part,offset)
        if lex:errors.extend(f"выражение {number}: {msg}" for msg in lex)
        else:
            try:Parser(tokens).parse()
            except (ParseError,RecursionError) as e:
                errors.append(f"выражение {number}: {e or 'слишком глубокая вложенность'}")
        offset+=len(part)+1
    return not errors,errors

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    group=arg.add_mutually_exclusive_group(required=True)
    group.add_argument("-e","--expression")
    group.add_argument("-f","--file",type=Path)
    args=arg.parse_args()
    text=args.expression if args.expression is not None else args.file.read_text(encoding="utf-8")
    ok,errors=recognize(text)
    print("Accepted" if ok else "Rejected")
    for err in errors:print(err)
    return 0 if ok else 1

if __name__=="__main__":raise SystemExit(main())
