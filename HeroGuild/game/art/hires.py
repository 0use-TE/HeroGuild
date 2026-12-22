"""People in the town and the halls: the very pixels of the pack, doubled, because those places are counted in half pixels."""
import numpy as np
from PIL import Image
def refine(im): a=np.array(im.convert("RGBA"));a[a[...,3]<250]=0;return Image.fromarray(a.repeat(2,0).repeat(2,1))
def coarse(im):
    """whatever was drawn onto a doubled figure (mugs, arms, a lute) falls into the same grid: each 2x2 block takes its commonest colour, the darkest if it is a draw"""
    a=np.array(im.convert("RGBA"));h,w=a.shape[:2];a[a[...,3]<128]=0;a[...,3][a[...,3]>0]=255;a[(a[...,3]>0)&(a[...,:3].astype(int).sum(2)<75)]=(0,0,0,255)
    b=np.stack([a[0::2,0::2],a[0::2,1::2],a[1::2,0::2],a[1::2,1::2]],2).astype(int);n=(b[:,:,:,None]==b[:,:,None]).all(-1).sum(-1);full=(b[...,3]>0).sum(2)>=2;s=n*10000-b[...,:3].sum(-1)-(b[...,3]==0)*100000
    o=np.take_along_axis(b,s.argmax(2)[...,None,None],2)[:,:,0].astype(np.uint8);o[~full]=0;return Image.fromarray(o.repeat(2,0).repeat(2,1))
