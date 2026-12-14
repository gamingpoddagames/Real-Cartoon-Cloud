"""V22 correct 2D public-bus interior without walking passengers.

The view is from the rear facing the windshield: driver in FRONT RIGHT,
front-left boarding door, mirrored windows, roof handles, 2+2 seat banks and
narrow center aisle. Seated character sits in left aisle seat, and stationary
male has a planted-foot handhold. Neither moves across the bus cabin.
"""
from __future__ import annotations
from math import sin
from cinema_v20 import wrap,side_windows,ceiling,driver,seat_rows,cabin_seat
from illustrator import rect,path
from human_walk_clean import draw

def passenger_positions(t=0):
    """World coordinates are stable; only <1px bus body movement is permitted."""
    sway=0.35*sin(t*1.45)
    return {
        "woman":{"x":465.,"y":703.+sway,"state":"sit"},
        "man":{"x":650.,"y":704.+sway,"state":"hold_rail"},
        "driver":{"x":950.,"y":405.+sway,"state":"sit"},
        "bus_sway":sway
    }

def interior(t=0):
    pts=passenger_positions(t)
    # A tiny common y displacement prevents impossible rail/hand sliding:
    # bus cabin, handhold and people move as ONE physical unit.
    dy=pts["bus_sway"]
    parts=[
      f'<g id="v22-bus-inside-no-walking" data-actor-states="sit,hold_rail" transform="translate(0 {dy:.2f})">',
      rect(0,0,1280,720,"#ddd4c1"),
      side_windows(t),
      # Front upper windshield behind driver; sightline toward road.
      path("M407 172 L870 172 L865 453 L409 451 Z","#d1d7cb","#5f7675",5),
      path("M421 189 H854 L849 417 H428 Z","#9dc7cc","#526d76",4),
      path("M439 336 Q639 278 844 330 L846 419 H426 Z","#89a58f","none"),
      path("M464 271 Q628 248 811 281",stroke="#e5efdd",sw=5),
      # Far left boarding door, physically separated from driver.
      path("M260 260 L407 253 L410 479 L263 479 Z","#92abb0","#566d72",4),
      path("M281 278 L391 277 L391 418 L280 419 Z","#bad6cf","#526c75",3),
      path("M291 458 H409 M304 470 H408",stroke="#9b9b8e",sw=4),
      # Dashboard must be before passenger rows (the back of the driver).
      path("M247 459 H1064 L1134 505 H168 Z","#7c8077","#596768",3),
      ceiling(),
      driver(),
      # Center aisle has visible floor perspective; stays completely clear.
      path("M591 482 L699 482 L812 720 H475 Z","#6f7470","#4b5656",3),
      path("M601 490 L687 490 L779 720 H514 Z","#58696b","none"),
      path("M606 490 L516 720 M684 490 L773 720",stroke="#aab3a9",sw=2.8),
      seat_rows(),
      # Fixed chrome handrails are on the same layer as the actors. The
      # grip point must be on right bar x=735 (not arbitrary empty air).
      path("M541 178 L521 716",stroke="#829b99",sw=11),
      path("M541 178 L521 716",stroke="#f5f0df",sw=3),
      path("M735 177 L735 716",stroke="#829b99",sw=11),
      path("M735 177 L735 716",stroke="#f5f0df",sw=3),
      # Left aisle seat row 2 y~626, cushion y~632. Woman pelvis y~632.
      draw("female",465,703,.73,state="sit",t=t,expression="listen"),
      # Male feet remain planted and hand remains on the pole at world 735,414.
      draw("male",650,704,.90,state="hold_rail",t=t,
           rail=((735-650)/.90,(414-704)/.90),expression="neutral"),
      # Close seat backs at the extreme edge only: never cover faces/aisle.
      cabin_seat(62,840,1.35,4,0),
      cabin_seat(1223,840,1.35,4,3),
      path("M0 668 Q114 643 200 699 L212 720 H0 Z","#335b6e","#294758",3),
      path("M1094 698 Q1180 646 1280 671 V720 H1075 Z","#335b6e","#294758",3),
      '</g>'
    ]
    return wrap(parts)
