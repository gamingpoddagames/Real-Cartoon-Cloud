"""Original reusable cut-out art. Art is separate from animation and stored as SVG parts."""
import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parent
INK='#242438'
DEFS='''<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#54c8f6"/><stop offset="1" stop-color="#e7f9ea"/></linearGradient>
<linearGradient id="ground" x2="0" y2="1"><stop stop-color="#9cce65"/><stop offset="1" stop-color="#4d9b46"/></linearGradient>
<linearGradient id="road" x2="0" y2="1"><stop stop-color="#ffe0ac"/><stop offset="1" stop-color="#d9a66e"/></linearGradient>
<radialGradient id="skin" cx=".33" cy=".28" r=".85"><stop stop-color="#fff8df"/><stop offset="1" stop-color="#e8ac80"/></radialGradient>
<linearGradient id="blue" x2=".8" y2="1"><stop stop-color="#36bbff"/><stop offset=".5" stop-color="#1876dd"/><stop offset="1" stop-color="#1556b3"/></linearGradient>
<linearGradient id="violet" x2=".8" y2="1"><stop stop-color="#e6a1f9"/><stop offset=".55" stop-color="#b14ada"/><stop offset="1" stop-color="#7539a5"/></linearGradient>
<linearGradient id="red" x2=".7" y2="1"><stop stop-color="#ff735b"/><stop offset="1" stop-color="#c62836"/></linearGradient>
<linearGradient id="leaf" x2=".5" y2="1"><stop stop-color="#a4dd62"/><stop offset="1" stop-color="#257a45"/></linearGradient>
<linearGradient id="wood" x2="1" y2=".3"><stop stop-color="#ad7349"/><stop offset="1" stop-color="#67422e"/></linearGradient>'''
def path(d,fill='none',stroke=INK,sw=3):
 return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
def ell(x,y,rx,ry,fill,stroke='none',sw=1):
 return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def box(x,y,w,h,fill,rx=0,stroke='none',sw=1):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def g(s,tr):return f'<g transform="{tr}">{s}</g>'
PARTS={}
# The head origin is the neck attachment. Separate mouths, eyes and eyebrows.
PARTS['ruwan_head']=path('M-42 -38 Q-57 -51 -57 -76 Q-58 -117 -23 -132 Q18 -150 53 -122 Q71 -106 70 -77 Q76 -72 78 -62 Q74 -54 67 -53 Q64 -22 37 -10 Q2 5 -26 -12 Q-42 -19 -42 -38Z','url(#skin)',INK,4)+ell(-44,-58,13,17,'#efbf98',INK,3)+path('M-49 -64 Q-38 -70 -39 -56','none','#bc805e',2)+path('M-51 -83 Q-61 -107 -41 -127 Q-15 -150 19 -139 Q46 -135 59 -114 L41 -107 L30 -125 L16 -108 L3 -124 L-15 -101 L-31 -107 L-39 -73Z','#242438',INK,3)+path('M-55 -106 Q-62 -151 -13 -157 Q41 -170 62 -125 L44 -115 Q14 -132 -20 -115 L-51 -95Z','url(#red)',INK,4)+path('M-49 -116 Q-74 -100 -81 -84 Q-82 -74 -67 -78 Q-43 -91 -23 -112Z','url(#red)',INK,4)+path('M-34 -143 Q-5 -157 26 -147','none','#ffb19b',4)+path('M-15 -153 Q-4 -140 0 -126','none','#ac2738',2)+ell(52,-48,9,4,'#ef9f8e')
PARTS['mala_head']=path('M-41 -82 Q-90 -111 -91 -69 Q-96 -43 -70 -23 Q-61 -35 -62 -52 Q-46 -63 -41 -82Z','#322137',INK,4)+path('M-61 -94 Q-82 -90 -84 -71','none','#75516b',4)+ell(-58,-88,11,14,'#bd57e4',INK,3)+path('M-48 -69 Q-56 -119 -16 -137 Q23 -149 52 -115 Q72 -92 65 -62 Q68 -35 46 -17 Q8 7 -25 -12 Q-49 -28 -48 -69Z','url(#skin)',INK,4)+path('M-48 -67 Q-73 -114 -24 -139 Q12 -156 45 -130 Q67 -115 67 -85 Q38 -86 21 -117 Q3 -94 -20 -84 Q-30 -66 -48 -67Z','#302338',INK,4)+path('M-43 -118 Q-18 -137 15 -132','none','#77566e',5)+ell(-45,-55,10,13,'#efbf98',INK,3)+ell(50,-48,9,4,'#ef9f8e')+ell(-43,-43,4,4,'#ffc95e',INK,1)
PARTS['eyes_open']=ell(4,-77,17,23,'#fffdf8',INK,3)+ell(43,-75,14,21,'#fffdf8',INK,3)+ell(11,-76,8,13,'#272638')+ell(48,-74,7,12,'#272638')+ell(14,-81,3,4,'#fff')+ell(50,-79,2.7,3.6,'#fff')+path('M-11 -104 Q3 -113 15 -105 M32 -101 Q44 -108 54 -100','none',INK,4)
PARTS['eyes_blink']=path('M-9 -78 Q4 -67 16 -79 M32 -76 Q43 -66 53 -78 M-11 -103 Q3 -111 15 -103 M32 -101 Q44 -107 54 -100','none',INK,4)
PARTS['eyes_shocked']=ell(4,-77,19,24,'#fff',INK,3)+ell(43,-75,16,22,'#fff',INK,3)+ell(9,-74,5,7,INK)+ell(47,-73,5,7,INK)+path('M-11 -109 Q4 -118 17 -110 M30 -108 Q42 -116 56 -108','none',INK,4)
PARTS['mouth_smile']=path('M5 -44 Q30 -31 53 -48 Q40 -17 20 -27 Q9 -32 5 -44Z','#632a39',INK,3)+path('M8 -42 Q30 -32 49 -45 L45 -37 Q27 -28 11 -37Z','#fff8e8','none')
PARTS['mouth_open']=path('M7 -44 Q30 -35 51 -48 Q48 -19 29 -18 Q12 -20 7 -44Z','#602639',INK,3)+path('M12 -41 Q29 -35 47 -45 L45 -37 Q30 -29 14 -36Z','#fff9e8','none')+ell(31,-25,11,6,'#f4818d')
PARTS['mouth_o']=ell(30,-36,12,14,'#602639',INK,3)+ell(31,-29,7,4,'#f4818d')
PARTS['ruwan_body']=path('M-21 -9 Q-3 -3 15 -10 L38 4 L50 26 L31 39 L23 27 L29 84 Q5 96 -31 86 L-24 27 L-35 37 L-54 21 L-40 0Z','url(#blue)',INK,4)+path('M-24 -7 Q-7 10 16 -9','none','#124b9f',4)+path('M-20 76 Q5 72 22 51','none','#104eaf',3)+path('M-33 4 L-43 19 M30 4 L42 24','none','#8edcff',3)
PARTS['mala_body']=path('M-19 -8 Q-1 -1 14 -9 L28 3 L33 29 L19 32 L16 48 L48 86 Q7 104 -48 86 L-18 48 L-20 29 L-34 27 L-28 4Z','url(#violet)',INK,4)+path('M-18 -5 Q-1 11 14 -7','none','#7830a6',4)+path('M-18 49 Q0 57 16 49 M-7 56 L-20 87 M14 56 L29 87','none','#8a36b7',3)
# Independent limbs have an attachment at (0,0), ending at (0,50).
PARTS['upper_arm']=path('M-6 -2 Q0 -6 6 -2 L5 46 Q0 53 -5 46Z','#343143',INK,2)
PARTS['lower_arm']=path('M-5 -3 Q0 -6 5 -3 L5 45 Q0 52 -5 45Z','#343143',INK,2)
PARTS['upper_leg']=path('M-8 -3 Q0 -7 8 -3 L7 47 Q0 54 -7 47Z','#323042',INK,2.5)+path('M-3 4 L-3 40','none','#565064',2)
PARTS['lower_leg']=path('M-7 -3 Q0 -6 7 -3 L6 47 Q0 53 -6 47Z','#323042',INK,2.5)
PARTS['hand']=path('M-9 -11 Q-15 -12 -16 -3 Q-23 -2 -18 5 L-9 13 Q1 17 12 9 Q18 3 13 -4 Q10 -10 5 -6 Q0 -14 -5 -8Z','#fffdf3',INK,3)+path('M-8 -3 Q-1 -7 3 -1 M1 4 Q6 -1 10 3','none','#b8a99a',2)
PARTS['shoe']=path('M-15 -17 Q-6 -23 7 -13 L19 -9 Q37 -6 39 8 Q39 16 24 17 L-17 17 Q-25 12 -23 2 L-19 -9Z','#fbfcf4',INK,4)+path('M-21 9 Q0 14 36 8 L36 14 Q11 20 -17 16Z','#9aa4b4',INK,2)+path('M-4 -13 L9 -8 M-9 -8 L5 -3 M-14 -3 L-1 2','none','#788799',3)+path('M16 -7 Q30 -4 32 2','none','#fff',3)
PARTS['banana']=path('M0 0 Q-12 -24 -34 -20 Q-38 -11 -12 -3 Q-38 -4 -48 14 Q-21 17 0 8 Q18 23 43 13 Q36 -2 13 -5 Q22 -22 12 -32Z','#ffdb32','#976021',3)+path('M-24 4 Q-6 0 4 -14 M5 4 Q23 11 32 12','none','#fff4a0',4)
PARTS['bird']=path('M-25 0 Q-8 -14 0 0 Q8 -14 25 0 Q8 -6 0 7 Q-8 -6 -25 0Z','#4b6377','none')
PARTS['butterfly']=path('M0 0 Q-27 -30 -25 -3 Q-20 17 0 5 Q20 17 25 -3 Q27 -30 0 0Z','#ffd25d','#9b4c4b',2)+path('M0 -5 L0 12','none','#593a50',3)
PARTS['leaf_cluster']=ell(0,0,55,31,'url(#leaf)')+ell(-23,-15,33,24,'url(#leaf)')+ell(22,-17,32,23,'url(#leaf)')+path('M-36 2 Q0 -12 36 0','none','#b1db70',2)
def export():
 dest=ROOT/'assets';dest.mkdir(exist_ok=True)
 manifest={}
 for name,art in PARTS.items():
  (dest/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -170 200 290"><defs>{DEFS}</defs>{art}</svg>',encoding='utf8')
  manifest[name]={'file':name+'.svg','pivot':[0,0]}
 (dest/'manifest.json').write_text(json.dumps(manifest,indent=2))
 return dest
if __name__=='__main__':print(export())
