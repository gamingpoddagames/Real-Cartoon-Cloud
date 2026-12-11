"""Production patch: continuous tapered human limbs using the V2 drawing approach.
Preserves existing scene IK, role costumes and audio-driven facial animation.
"""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/'andare_adult.py'
s=p.read_text()
start=s.index('def limb(c,r,k,e,widths,col):')
end=s.index('\ndef ',start+1)
new="""def limb(c,r,k,e,widths,col):
    # A single continuous outline with both joints on the authored IK skeleton.
    n1=perp(r,k);n2=perp(k,e)
    n=((n1[0]+n2[0])/2,(n1[1]+n2[1])/2)
    length=math.hypot(*n)
    n=(n[0]/length,n[1]/length) if length>.15 else n1
    a,b,z=[offset(p,q,w) for p,q,w in zip((r,k,e),(n1,n,n2),widths)]
    aa,bb,zz=[offset(p,q,-w) for p,q,w in zip((r,k,e),(n1,n,n2),widths)]
    sh(c,[('M',*a),('Q',*mix(a,b,.55),*b),('Q',*mix(b,z,.55),*z),('Q',*e,*zz),('Q',*mix(zz,bb,.55),*bb),('Q',*mix(bb,aa,.55),*aa),('Q',*r,*a),('Z',)],col,INK,.9)
    sh(c,[('M',*mix(aa,bb,.45)),('Q',*bb,*mix(bb,zz,.65))],None,DARK,.55)
"""
s=s[:start]+new+s[end:]
compile(s,str(p),'exec');p.write_text(s)
p=root/'cast_vector_v3.py'
s=p.read_text()
s=s.replace("walking=p.get('motion') in ('walk','depth_walk')","walking=p.get('motion') in ('walk','depth_walk','run')")
compile(s,str(p),'exec');p.write_text(s)
print('Integrated continuous human limb contours with original role-specific rig')
