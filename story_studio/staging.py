"""Physically checked blocking for story cartoons.

Buses wait in a vehicle lane; people wait on the SIDEWALK behind the curb.
Inside, a walking passenger cannot magically grip empty air: their palm
must finish at the same world-space point on a drawn vertical bus handrail.
All numerical locations are 1280x720 SVG-pixel coordinates.
"""
from __future__ import annotations
from dataclasses import dataclass
from html import escape

SIDEWALK_FOOT_Y=554
ROAD_START_Y=576
BUS_INTERIOR_FOOT_Y=697
RAIL_X=743
RAIL_HAND_Y=370

@dataclass(frozen=True)
class Blocking:
    role: str
    pose: str
    x: float
    feet_y: float

def stage_positions(scene):
    place=scene["location"]
    cast=[name for name in scene.get("cast",[]) if not (place=="bus_inside" and name=="driver")]
    pose_map=scene.get("poses",{})
    actors=[]
    if place=="bus_stop":
        # The parked red bus occupies x~600–1040. Put waiting people
        # on the LEFT-hand pavement x<550; never overlay the bus roof.
        # Road starts at y=576, while these people's shoes sit on y=554.
        slots={1:[354],2:[194,430],3:[136,324,518],4:[104,231,372,526]}
        xs=slots.get(min(len(cast),4),slots[4])
        return [Blocking(name,"stand" if pose_map.get(name)=="walk" else pose_map.get(name,"stand"),
                         xs[i],SIDEWALK_FOOT_Y)
                for i,name in enumerate(cast[:4])]
    if place=="bus_inside":
        # Seated people occupy the seats; standing riders occupy the aisle.
        # The first standing rider is aligned with the *visible* right pole.
        seats=[866,401,1014,273]
        aisle=[650,682]
        ns=na=0
        for name in cast[:4]:
            pose=pose_map.get(name,"stand")
            if pose=="walk":pose="stand"
            if pose=="sit":
                x=seats[min(ns,len(seats)-1)];ns+=1
            else:
                x=aisle[min(na,len(aisle)-1)];na+=1
            actors.append(Blocking(name,pose,x,BUS_INTERIOR_FOOT_Y))
        return actors
    xs={1:[640],2:[458,835],3:[265,640,1020],4:[195,493,799,1064]}.get(min(len(cast),4),[195,493,799,1064])
    for i,name in enumerate(cast[:4]):
        actors.append(Blocking(name,pose_map.get(name,"stand"),xs[i],650))
    return actors

def rail_hand_local(actor,scale):
    """Convert physically drawn world handrail point to same actor's SVG rig."""
    if scale<=0:raise ValueError("Scale must be positive")
    return ((RAIL_X-actor.x)/scale,(RAIL_HAND_Y-actor.feet_y)/scale)

def rail_svg():
    """Visible metallic vertical pole bolted to actual roof and bus floor."""
    return (
        f'<g id="bus-vertical-handrail" data-pole-x="{RAIL_X}" '
        f'data-grip-y="{RAIL_HAND_Y}">'
        f'<path d="M{RAIL_X} 173 L{RAIL_X} 716" fill="none" '
        'stroke="#566b6c" stroke-width="13" stroke-linecap="round"/>'
        f'<path d="M{RAIL_X-2} 175 L{RAIL_X-2} 714" fill="none" '
        'stroke="#dfeddf" stroke-width="5" stroke-linecap="round"/>'
        f'<ellipse cx="{RAIL_X}" cy="179" rx="17" ry="9" '
        'fill="#889f96" stroke="#4e6564" stroke-width="2"/>'
        f'<ellipse cx="{RAIL_X}" cy="714" rx="14" ry="7" '
        'fill="#7f9086" stroke="#4e6564" stroke-width="2"/>'
        '</g>'
    )

def handbag_svg(x=1005,y=613):
    """Bag visibly resting on a bus cushion next to the seated passenger."""
    return (
      '<g id="story-prop-handbag" data-location="bus-seat">'
      f'<path d="M{x-15} {y-12} Q{x-19} {y-33} {x} {y-35} '
      f'Q{x+19} {y-33} {x+15} {y-12}" fill="none" '
      'stroke="#64402d" stroke-width="6"/>'
      f'<path d="M{x-29} {y-13} Q{x} {y-22} {x+29} {y-13} '
      f'L{x+32} {y+25} Q{x} {y+35} {x-32} {y+25}Z" '
      'fill="#967250" stroke="#543f30" stroke-width="3"/>'
      f'<path d="M{x-26} {y-7} L{x+28} {y-7}" '
      'stroke="#c9a67b" stroke-width="3"/>'
      f'<circle cx="{x+20}" cy="{y+4}" r="4" fill="#d6b071"/>'
      '</g>'
    )
