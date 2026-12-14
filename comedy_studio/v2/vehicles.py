"""Detailed original 2D Sri Lankan route-bus drawing, procedural wheel animation."""
import math


def bus(t, x=None, y=250):
    if x is None:
        u=max(0,min(1,t/3.4))
        u=u*u*(3-2*u)
        x=-910+1020*u
    angle= -360*(min(t,3.4)*1.75)  # wheels stop when bus parks
    chunks=[f'<g transform="translate({x:.1f},{y})">']
    chunks += [
      '<defs><linearGradient id="busPaint" x2="0" y2="1"><stop stop-color="#df7064"/><stop offset=".38" stop-color="#ba4942"/><stop offset=".82" stop-color="#9a3432"/><stop offset="1" stop-color="#742d31"/></linearGradient><linearGradient id="chrome" x2="0" y2="1"><stop stop-color="#f4f0e0"/><stop offset=".48" stop-color="#9eabae"/><stop offset="1" stop-color="#626b6d"/></linearGradient></defs>',
      '<ellipse cx="432" cy="303" rx="480" ry="31" fill="#171e20" opacity=".35"/>',
      '<path d="M43 8 H795 Q843 9 854 69 V237 Q852 258 823 258 H35 Q9 257 9 226 V85 Q10 24 43 8Z" fill="url(#busPaint)" stroke="#592c2c" stroke-width="6"/>',
      '<path d="M43 8 H795 Q825 8 840 41 H21 Q26 12 43 8Z" fill="#e3dfce" opacity=".85"/>',
      '<path d="M14 158 H850 V211 H14Z" fill="#e4d6b0"/>',
      '<path d="M13 165 H849" stroke="#7e3b2f" stroke-width="8" opacity=".65"/>',
      '<path d="M22 220 H842" stroke="#652c2c" stroke-width="6"/>',
      '<path d="M32 58 Q31 43 50 43 H755 Q781 43 783 61 V152 H30Z" fill="#d7ddd4" stroke="#e2dbc5" stroke-width="6"/>',
      '<path d="M38 64 H775 V146 H38Z" fill="url(#glass)"/>',
      '<path d="M34 142 L160 65 H178 L62 142" fill="#eff6ed" opacity=".26"/>',
      '<path d="M280 142 L430 65 H454 L315 142" fill="#eff6ed" opacity=".23"/>',
      '<path d="M548 143 L703 65 H721 L579 143" fill="#eff6ed" opacity=".24"/>',
      '<path d="M29 43 H787 V52 H29Z" fill="#564a43"/>',
      '<path d="M796 38 H822 V175 H796Z" fill="#8c3435" stroke="#462d2d" stroke-width="3"/>',
      '<path d="M804 65 H817 V139 H804Z" fill="#9cc6c1" opacity=".8"/>',
      '<rect x="802" y="155" width="36" height="18" rx="5" fill="#e5a55d" stroke="#573e32" stroke-width="4"/>',
      '<rect x="10" y="152" width="28" height="17" rx="4" fill="#dfbe82" stroke="#5b3b36" stroke-width="4"/>',
      '<path d="M35 238 H835" stroke="#cbad7d" stroke-width="5"/>',
      '<rect x="14" y="249" width="824" height="9" rx="4" fill="#575552"/>',
      '<rect x="-7" y="224" width="42" height="20" rx="7" fill="#3f4140"/>',
      '<rect x="825" y="224" width="43" height="20" rx="7" fill="#3f4140"/>',
      '<path d="M755 145 V248" fill="none" stroke="#442f2e" stroke-width="6"/>',
      '<path d="M767 146 V247" fill="none" stroke="#bc9d7b" stroke-width="2"/>',
      '<path d="M685 156 H743 V234 H685Z" fill="#8d3836" stroke="#dbb28c" stroke-width="3"/>',
      '<path d="M700 193 H737" stroke="#e4cbae" stroke-width="3"/>',
      '<path d="M690 219 H739" stroke="#5e3733" stroke-width="3"/>',
      '<text x="415" y="196" font-family="DejaVu Sans,sans-serif" font-size="26" font-weight="bold" letter-spacing="2" text-anchor="middle" fill="#6f3432">CITY EXPRESS</text>',
      '<rect x="338" y="13" width="189" height="37" rx="7" fill="#303f41" stroke="#d3ba8d" stroke-width="4"/>',
      '<text x="430" y="39" fill="#f4deb2" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-size="21" font-weight="bold">NEGOMBO</text>',
    ]
    # Hand-illustrated volume, headlight details, fixtures and metallic reflections.
    chunks += [
      '<path d="M32 66 Q35 19 85 17 H772" fill="none" stroke="#f5aaa0" stroke-width="5" opacity=".55"/>',
      '<path d="M39 209 H815" fill="none" stroke="#f2d5b4" stroke-width="4" opacity=".67"/>',
      '<path d="M40 228 H805" fill="none" stroke="#6e3031" stroke-width="4" opacity=".8"/>',
      '<path d="M62 174 H655" fill="none" stroke="#f8ebd0" stroke-width="3" opacity=".5"/>',
      '<path d="M32 248 H843" fill="none" stroke="url(#chrome)" stroke-width="10" opacity=".78"/>',
      '<path d="M36 254 H840" fill="none" stroke="#343f42" stroke-width="2"/>',
      '<path d="M835 66 Q858 54 865 65 L869 78 Q852 87 841 82Z" fill="#393e40" stroke="#bdbcae" stroke-width="4"/>',
      '<path d="M841 79 L825 101" fill="none" stroke="#646b68" stroke-width="6"/>',
      '<rect x="15" y="180" width="25" height="25" rx="4" fill="#ece2b6" stroke="#7c6856" stroke-width="4"/>',
      '<rect x="817" y="180" width="27" height="27" rx="4" fill="#f6dc9e" stroke="#7c6856" stroke-width="4"/>',
      '<path d="M19 189 L35 189 M822 188 H840" stroke="#fff9e7" stroke-width="3" opacity=".8"/>',
      '<rect x="60" y="232" width="104" height="9" rx="4" fill="#35484b" stroke="#d4b88c" stroke-width="2"/>',
      '<rect x="294" y="228" width="302" height="5" rx="2" fill="#e7bb9e" opacity=".72"/>',
      '<rect x="365" y="241" width="132" height="18" rx="3" fill="#e8d7ae" stroke="#594139" stroke-width="3"/>',
      '<text x="432" y="255" text-anchor="middle" font-family="DejaVu Sans" font-size="12" font-weight="bold" fill="#514b43">WP • BUS 2026</text>',
      '<path d="M785 51 L785 150" fill="none" stroke="#b0ad9b" stroke-width="4"/>',
      '<path d="M84 13 H190 M605 13 H700" stroke="#eee6d1" stroke-width="3" opacity=".7"/>',
    ]
    # Window mullions, subtle reflection and passengers visible through tinted glass.
    for i in range(1,7):
        px=38+i*105
        chunks.append(f'<path d="M{px} 54 V147" stroke="#ddd8c7" stroke-width="8"/>')
    for cx in (115,325,515,620):
        chunks += [f'<ellipse cx="{cx}" cy="112" rx="20" ry="22" fill="#4a5c58" opacity=".65"/>',
                   f'<path d="M{cx-29} 145 Q{cx-27} 122 {cx} 129 Q{cx+24} 121 {cx+28} 145" fill="#5d6d62" opacity=".75"/>']
    for center in (169,706):
        chunks.append(f'<circle cx="{center}" cy="253" r="59" fill="#242728" stroke="#171819" stroke-width="7"/>')
        chunks.append(f'<circle cx="{center}" cy="253" r="36" fill="#b9b7ab" stroke="#595959" stroke-width="6"/>')
        chunks.append(f'<g transform="rotate({angle:.0f} {center} 253)">')
        for k in range(8):
            a=k*math.pi/4
            x1=center+13*math.cos(a);y1=253+13*math.sin(a)
            x2=center+30*math.cos(a);y2=253+30*math.sin(a)
            chunks.append(f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="#6f7978" stroke-width="6"/>')
        chunks.append('</g>')
        chunks.append(f'<circle cx="{center}" cy="253" r="11" fill="#737b7c" stroke="#b5b9b6" stroke-width="3"/>')
        chunks.append(f'<path d="M{center-64} 251 A64 64 0 0 1 {center+64} 251" fill="none" stroke="#7b3530" stroke-width="11"/>')
    chunks.append('</g>')
    return '\n'.join(chunks)
