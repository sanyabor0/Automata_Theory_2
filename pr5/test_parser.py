from parser import recognize
tests=[
("ab=ix+42;d=-(ab*v)",True),
("a=b=xl",True),
("12+(-v);z",True),
("a=(b=3)+ii",True),
("a=+--lxxxix",True),
("zz=0;ab/iv",True),
("a=iiii",False),
("abc=2",False),
("a=(x+1",False),
("a=2;;b=v",False),
("v=2",False),
("a=2+;c=@;d=ix",False),
("a+2=3",False),
("a=2;",False),
]
if __name__=="__main__":
    for text,expected in tests:
        ok,errors=recognize(text)
        assert ok==expected,(text,ok,errors)
        print(f"{text}: {'Accepted' if ok else 'Rejected'}")
        for err in errors:print("  "+err)
    print(f"Всего: {len(tests)}; все результаты совпали с ожидаемыми.")
