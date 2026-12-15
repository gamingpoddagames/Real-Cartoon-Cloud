"""Independent original 2D background plates for Sinhala Story Studio.

The background plate never includes the acting cast. Approved detailed PNG
art may replace each plate later without changing script planning.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"drawing_studio"))
from illustrator import path,rect,ell,line,tree,house,shop,bus,plant,base_street

def _floor(sky="#d2e3de",ground="#a1b89e",horizon=488):
    return rect(0,0,1280,720,sky)+rect(0,horizon,1280,720-horizon,ground)

def world(name,t=0):
    """Return inline SVG background scene components, 1280x720."""
    if name in ("street","bus_stop"):
        q=base_street(t)
        if name=="bus_stop":
            # Sidewalk/curb is a pedestrian zone; asphalt begins at y=576.
            # Draw it before the actual bus, so wheels remain visibly in
            # the vehicle lane and humans can stand on the raised pavement.
            q+=rect(0,540,1280,29,"#d9c9aa")
            q+=rect(0,569,1280,7,"#a79780")
            q+=path("M0 576 H1280",stroke="#f0ddbc",sw=3)
            # Wide, readable composition: vehicle fits the right half
            # while pedestrians remain in the unobstructed left half.
            q+=rect(462,387,112,34,"#346b6c","#c9baa0",2,5)
            q+='<text x="518" y="409" fill="#fff5d8" font-size="15" text-anchor="middle" font-family="DejaVu Sans">BUS STOP</text>'
            q+=rect(513,421,8,120,"#737e76")
            q+=bus(915,605,.86,t=0)  # parked, wheels on asphalt; fully in frame
        return q
    if name=="village":
        q=_floor("#d8e9db","#86ac82",458)
        q+=path("M0 390 Q370 300 640 393 Q880 286 1280 394 V520 H0Z","#a4c5a4","none")
        for x,y,scale,c in ((250,545,1.12,"#bda991"),(899,532,.94,"#bdb09e")):
            q+=house(x,y,scale,color=c)
        q+=tree(87,573,1.0,t=t)+tree(1158,575,.92,t=t)
        q+=path("M492 720 L573 530 L744 535 L854 720Z","#c4b69a","#a38d70",3)
        q+=plant(400,581,.65)+plant(987,556,.66)
        return q
    if name=="home":
        q=_floor("#d5cdbd","#9f8f7b",535)
        q+=rect(0,0,1280,515,"#d6c4ad")
        q+=rect(0,0,1280,42,"#b59b81")
        q+=rect(0,497,1280,18,"#9f7b60")
        q+=rect(77,153,204,335,"#956c4f","#6c5845",6,8)
        q+=rect(102,194,143,236,"#72513d","#ad9371",4,4)
        q+=rect(894,128,294,268,"#85a6ae","#f1e8d3",14,9)
        q+=line(1040,128,1040,396,"#d8dfd6",7)+line(894,265,1188,265,"#d8dfd6",7)
        q+=rect(331,480,440,25,"#83624a","#463b31",4,8)
        for x in (378,708):q+=rect(x,502,21,134,"#594a3e")
        q+=rect(786,502,226,118,"#9f6958","#77584c",5,10)
        q+=ell(1060,488,72,21,"#d0b88c")
        return q
    if name=="school":
        q=_floor("#ece8cf","#a79778",534)
        q+=rect(0,0,1280,534,"#d8caa9")
        q+=rect(101,80,1078,275,"#556c58","#eee0c3",14,9)
        q+=rect(120,100,1038,232,"#31523e")
        q+=rect(0,426,1280,44,"#e8d8b7")
        for row in range(2):
            for x in (210,505,800,1095):
                y=500+row*105
                q+=rect(x-100,y,185,22,"#b78e65","#695647",3,6)
                q+=rect(x-88,y+21,15,76,"#776c62")
                q+=rect(x+68,y+21,15,76,"#776c62")
        q+=rect(1131,358,40,64,"#e7dbba","#92816d",2,3)
        return q
    if name=="palace":
        q=_floor("#eadbc5","#a98e71",620)
        q+=rect(0,0,1280,535,"#c6a57f")
        q+=path("M0 0 H1280 L1140 112 H139Z","#ab754f","#805c45",5)
        for x in (125,390,890,1155):
            q+=rect(x-27,103,54,520,"#e2c7a2","#9d7d5d",3)
            q+=ell(x,128,46,21,"#f0d7b5","#997b59",3)
            q+=rect(x-49,606,99,22,"#bd9770")
        q+=rect(474,222,332,299,"#965b41","#6e4a39",5,16)
        q+=rect(517,269,246,253,"#ba8455","#d6ab69",8,6)
        q+=rect(558,323,161,182,"#8c4850","#6f383f",5,12)
        q+=ell(639,295,86,27,"#dfb66b","#9f713e",4)
        q+=path("M0 645 H1280",stroke="#f0dfb4",sw=5)
        return q
    if name=="forest":
        q=_floor("#b6d9d7","#608b6c",492)
        q+=path("M0 421 Q300 324 630 428 Q990 342 1280 419 V580 H0Z","#4d8069","none")
        q+=path("M0 571 Q420 534 700 581 Q980 543 1280 560 V720 H0Z","#70936b","none")
        for x,y,s in ((92,613,1.4),(340,572,.95),(670,544,.72),(975,565,.9),(1250,605,1.35)):
            q+=tree(x,y,s,t=t)
        q+=path("M454 720 Q490 655 630 614 Q725 625 837 720Z","#9b9071","#5f7f69",2)
        return q
    if name=="market":
        q=base_street(t)
        for x in (260,588,1000):
            q+=shop(x,525,.64)
            q+=rect(x-85,363,170,17,"#b9765e","#855d49",2,4)
            for i in range(4):
                q+=rect(x-68+i*39,533,24,15,
                        ("#e89b6e","#78aa70","#e3c86a","#c87c67")[i])
        return q
    if name=="river":
        q=_floor("#bbd6df","#739c72",469)
        q+=path("M0 484 Q350 430 630 490 Q870 450 1280 483 V720 H0Z","#7b9e81","none")
        q+=path("M-25 639 Q390 529 670 591 Q1080 679 1315 553 V720 H-25Z","#5e9ca5","#4b7588",4)
        for y in (611,651,689):
            q+=path(f"M0 {y} Q300 {y-22} 630 {y} Q900 {y+17} 1280 {y-6}",
                    stroke="#b7dcd2",sw=2,extra='opacity=".48"')
        q+=tree(130,557,.94,t=t)+tree(1123,539,.85,t=t)
        return q
    if name=="bus_inside":
        # The driver's fixed cockpit, 2+2 seat rows and roof handholds are
        # a single original 2D bus interior background, not moving actors.
        from cinema_v20 import side_windows,ceiling,driver,seat_rows
        q=rect(0,0,1280,720,"#d9d1be")
        q+=side_windows(t)
        q+=path("M407 171 L873 171 L867 451 L412 452Z","#b2c9c5","#617c7b",5)
        q+=path("M424 194 H853 L846 427 H429Z","#93bfc4","#536c70",4)
        q+=path("M432 344 Q608 277 850 341 V428 H428Z","#8eaa94","none")
        q+=path("M271 262 H398 V482 H271Z","#abc9c5","#6c8783",4)
        q+=ceiling()+driver()
        q+=path("M573 477 L715 477 L870 720 H397Z","#697a73","#52615f",4)
        q+=seat_rows()
        # Separate fixed front-left support and a fully rendered right
        # standing passenger pole. Both run from bus roof to the floor.
        from staging import rail_svg
        q+=path("M523 167 L523 717",stroke="#bcc8c1",sw=9)
        q+=rail_svg()
        return q
    raise ValueError(f"Unsupported background {name}")
