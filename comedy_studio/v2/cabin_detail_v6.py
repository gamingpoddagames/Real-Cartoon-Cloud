"""Structural details from ordinary Sri Lankan public bus cabin layout.

Only hand-authored SVG shapes: 2D perspective, no AI/3D/paid assets.
These are interior fittings; must not replace the spatial seat/driver topology.
"""
from math import sin

def f(x): return f"{x:.2f}"

def interior_fittings(t):
    """Place fittings behind passengers but in front of the shell."""
    q=['<g id="v6-rearward-cabin-fittings">',
      # Visible roof depth, lamps, two overhead luggage shelves.
      '<path d="M0 117 L438 165 M1280 117 L851 165" stroke="#6b7971" stroke-width="13"/>',
      '<path d="M0 127 L433 171 M1280 127 L855 171" stroke="#e8d6b6" stroke-width="4"/>',
      '<path d="M0 179 L422 207 M1280 179 L863 207" stroke="#ab9e84" stroke-width="5"/>',
      '<path d="M0 206 L431 216 M1280 206 L855 216" stroke="#ded0ac" stroke-width="4"/>',
      '<path d="M24 178 L420 209 M1258 178 L872 209" stroke="#f1e3bd" stroke-width="3" opacity=".65"/>',
      # Three sturdy pillars, no free-floating handles.
      '<path d="M474 180 L482 513 M849 178 L832 519" stroke="#c3af8b" stroke-width="11"/>',
      '<path d="M477 182 L485 510 M851 181 L834 520" stroke="#f7e5bd" stroke-width="3" opacity=".7"/>',
      # Entry-step handrail (front-left), left support to driver zone partition.
      '<path d="M510 269 L512 480 Q511 496 490 514" stroke="#d8c7a5" stroke-width="9" fill="none"/>',
      '<path d="M507 273 L510 480" stroke="#fff0cd" stroke-width="2"/>',
      # Lighted overhead diffuser and safety indicator.
      '<path d="M539 11 H747 L717 51 H571Z" fill="#c4c2ab" stroke="#8d988c" stroke-width="3"/>',
      '<path d="M564 24 H726 L714 38 H576Z" fill="#f8f3d8"/>',
      '<rect x="716" y="75" width="93" height="28" rx="4" fill="#6b756a" stroke="#d1c0a2" stroke-width="3"/>',
      '<text x="762" y="94" font-family="DejaVu Sans" font-size="12" fill="#f8e2ad" text-anchor="middle">EXIT</text>',
      # Aisle floor panel seams follow actual taper; not straight across seats.
      '<path d="M585 398 L705 398 M559 457 H736 M531 523 H775 M496 607 H808" stroke="#c1bcb1" stroke-width="3" opacity=".35"/>',
      '<path d="M600 384 L473 716 M687 384 L847 717" stroke="#353d3d" stroke-width="2" opacity=".3"/>',
      # Passenger-side sidewall panel line beneath windows.
      '<path d="M0 487 L419 407 M1280 487 L861 407" stroke="#656e69" stroke-width="5" opacity=".48"/>',
      '<path d="M0 507 L427 419 M1280 507 L858 419" stroke="#ded8c6" stroke-width="3" opacity=".55"/>']
    # Seat back handles and loose straps are anchored to the ceiling rail.
    for i,x in enumerate((532,590,649,706,758)):
        sway=1.5*sin(t*2.1+i*.85)
        q.append(f'<path d="M{x} 157 v33" stroke="#727d73" stroke-width="4"/>')
        q.append(f'<g transform="rotate({f(sway)} {x} 194)"><path d="M{x-11} 193 Q{x} 209 {x+11} 193 L{x+8} 183 H{x-8}Z" fill="#d4bd8d" stroke="#91816b" stroke-width="3"/></g>')
    q.append('</g>')
    return ''.join(q)

def dialogue_fittings(t):
    """Depth cues, wall/roof construction for side-facing dialogue location."""
    q=['<g id="v6-dialogue-fittings">',
      '<path d="M0 0 H1280 V139 H0Z" fill="#e4ddcb" opacity=".55"/>',
      '<path d="M0 102 H1280" stroke="#989a88" stroke-width="11"/>',
      '<path d="M0 113 H1280" stroke="#f5e2c1" stroke-width="4"/>',
      '<path d="M0 143 H1280" stroke="#707f75" stroke-width="6"/>',
      '<path d="M0 476 H1280" stroke="#8d9587" stroke-width="12"/>',
      '<path d="M0 491 H1280" stroke="#d6cdb4" stroke-width="5"/>',
      # Sidewall scuff panels and the continuous interior sill.
      '<path d="M0 515 H1280 V567 H0Z" fill="#9b9d91" opacity=".28"/>',
      '<path d="M0 532 H1280" stroke="#d7c7a8" stroke-width="3" opacity=".75"/>',
      # Foreground handrail anchors into the floor; not a hovering bar.
      '<path d="M1100 156 V696" stroke="#cbb796" stroke-width="11"/>',
      '<path d="M1103 154 V697" stroke="#f8e7c5" stroke-width="3" opacity=".7"/>',
      '<path d="M100 159 H1180" stroke="#d3c4aa" stroke-width="9"/>',
      '<path d="M100 156 H1180" stroke="#fff0cd" stroke-width="3" opacity=".5"/>']
    for x in (220,410,595,785,965):
        sway=1.9*sin(t*2.6+x*.03)
        q.append(f'<g transform="rotate({f(sway)} {x} 167)"><path d="M{x} 166 V213" stroke="#727873" stroke-width="5"/><path d="M{x-15} 211 Q{x} 233 {x+15} 211 L{x+10} 198 H{x-10}Z" fill="#d1b686" stroke="#847b69" stroke-width="3"/></g>')
    q.append('</g>')
    return ''.join(q)
