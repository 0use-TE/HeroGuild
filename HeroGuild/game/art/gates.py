"""What a find lies on, and the gates (paygates.py)"""
import paygates
from film import Flat
def plinth():
    """what a find lies on: a squat stone with a worn cloth over it"""
    p=Flat(24,13,3);p.slab(4,5,16,6,'stone',3.6);p.slab(3,10,18,2,'stone',4.2);p.slab(2,2,20,3,'stone',5);k=(abs(p.X-11.5)<5)&(p.Y>=2)&(p.Y<8-((p.X)%3==0));p.edge(k&(p.Y>4));p.put(k,'red',4);p.add(k&(p.Y==2),1.4);p.put(k&(p.Y==6),'gold',4.6)
    return p.bake((),0,(1,1,1),(1.1,1.,.92),4)
def everything():
    return {"rw_plinth":plinth(),**paygates.everything()}
