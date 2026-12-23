"""Small icons, doors and pickups."""
from PIL import Image
import json,os
hx=lambda s:tuple(int(s.lstrip('#')[i:i+2],16) for i in(0,2,4))+(255,)
def grid(rows,pal):
    im=Image.new("RGBA",(max(map(len,rows)),len(rows)))
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c!='.': im.putpixel((x,y),hx(pal[c]))
    return im
SH=dict(
 sword=["..........##",".........#a#","........#ab#",".......#ab#.","......#ab#..",".#...#ab#...",".##.#ab#....","..#yab#.....","..#yy#......",".#n#yy#.....","#n#.###.....","##.........."],
 ring=["....####....","...#aab#....","...#abc#....","....#b#.....","...#yyy#....","..#y###y#...",".#y#...#y#..",".#y#...#y#..",".#y#...#y#..","..#y###y#...","...#yyy#....","....###....."],
 amulet=["..#......#..",".#y#....#y#.",".#y#....#y#.","..#y#..#y#..","...#y##y#...","....#yy#....","...#yaay#...","..#yabbby#..","..#yabbcy#..","..#yybcyy#..","...#yyyy#...","....####...."],
 boot=["...#####....","...#abb#....","...#abb#....","...#yyy#....","...#abc#....","...#abc##...","...#abbbb#..","...#aabbbb#.","..#ababbbb#.","..#yyyyyyyy#","..##########","............"],
 shield=[".##########.",".#yyyyyyyy#.",".#yaabbbcy#.",".#yaabbbcy#.",".#yabyybcy#.",".#yabyybcy#.",".#yabbbbcy#.","..#yabbcy#..","..#yabbcy#..","...#ybcy#...","....#yy#....",".....##....."],
 book=["..########..",".#abbbbbb#..",".#abyybbb#..",".#aybbybb#..",".#aybbybb#..",".#abyybbb#..",".#abbbbbb#..",".#abbbbbb#..",".#wwwwwww#..",".#cwwwwww#..",".#ccccccc#..","..#######..."],
 feather=[".........##.",".......##a#.",".....##aab#.","....#aaabb#.","...#aabab#..","..#aababb#..","..#ababbc#..","..#babbc#...",".#bbbcc#....",".#n###......","#n#.........","#..........."],
 staff=["....####....","...#aaab#...","..#aaabbc#..","..#aabbbc#..","..#abbbcc#..","...#bbcc#...","....#nn#....","....#nn#....","....#nn#....","....#nn#....","....#nn#....",".....##....."])
RW=dict(
 stone=["....####....","...#wab#....","..#wwabb#...",".#wwaabbb#..",".#waaabbb#..",".#aaaabbc#..",".#aaaabbc#..",".#aaabbcc#..","..#aabbc#...","...#abc#....","....##......","............"],
 gold=["............","....#####...","...#YYYyy#..","..#YYyyyyo#.","..#Yy##yyo#.","..#Yyy#yyo#.","..#Yyy#yyo#.","..#Yy###yo#.","..#yyyyyoo#.","...#yyooo#..","....#####...","............"],
 shard=["............","......##....",".....#wa#...","..##.#wab#..",".#wa##aab#..",".#wab#abb#..",".#aab#abc#..","..#ab#abc#..","..#bc#bc#...","...##.##....","............","............"],
 heart=["............","..##...##...",".#rR#.#rr#..","#rRrr#rrrr#.","#rRrrrrrrr#.","#rrrrrrrrr#.",".#rrrrrrr#..","..#rrrrr#...","...#rrr#....","....#r#.....",".....#......","............"],
 tool=[".........#R#","........#Y#.",".......#n#..","....####n#..","...#ssgg##..","..#sggggg#..",".#sggggggg#.",".#ggggggdd#.",".#gggggddd#.","..#gddddd#..","...######...","............"],
 merit=["...######...","..#YYYYyy#..",".#YYyyyyyo#.",".#Yy#yy#yo#.",".#Yyyyyyyo#.","..#yy##yo#..","...#yyyo#...","..#r####r#..",".#rr#..#rr#.",".#r#....#r#.",".##......##.","............"])
BP={'#':'000000','y':'e0b04c','n':'8a5636','w':'f4f4f8','Y':'fff0a8','o':'a8742c','r':'d8404c','R':'ff9aa0','a':'9cd4ff','b':'54a5f4','c':'2f6ab8','s':'8c86a4','g':'4a4264','d':'2c2440'}
def everything(here):
    T=json.load(open(here+"/../data/items.json"))["tags"];O={}
    for k,r in SH.items():
        for t,v in T.items(): O[f"ic_{k}_{t}"]=grid(r,{**BP,**dict(zip("abc",v["color"]))})
    for k,r in RW.items(): O["rw_"+k]=grid(r,BP)
    return O
