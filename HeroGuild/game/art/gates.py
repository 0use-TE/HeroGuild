"""What a find lies on, and the gates (paygates.py)"""
import paygates
from film import Flat
def plinth():
    """what a find lies on: a squat stone with a worn cloth over it"""
    p=Flat(16,8,3);p.slab(3,3,10,4,'stone',3.6);p.slab(2,6,12,1,'stone',4.2);p.slab(1,1,14,2,'stone',5)
    return p.bake((),0,(1,1,1),(1.1,1.,.92),4)
def everything():
    return {"rw_plinth":plinth(),**paygates.everything()}
