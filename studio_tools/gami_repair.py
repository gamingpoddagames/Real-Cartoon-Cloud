"""Retry known deterministic repairs without modifying approved source."""
import json,os,subprocess,sys
from pathlib import Path
def main():
    report=Path('feature_output/gami_quality.json')
    history=Path('gami_repair_history.json')
    source=Path('gami_art.py')
    original=source.read_text()
    attempts=[]
    variants=[('baseline',original),
              ('original_orientation',original.replace("q['gami_yaw']=q['yaw']%360","q.pop('gami_yaw',None)")),
              ('original_pose',original.replace("for route in sc.get('gami_routes',[]):","for route in []:").replace("render_p=dict(p,legs=[dict(leg,joint=p.get('depth_knees',{}).get(i,leg['joint'])) for i,leg in enumerate(p['legs'])])","render_p=p"))]
    try:
        for name,code in variants:
            source.write_text(code)
            report.unlink(missing_ok=True)
            result=subprocess.run([sys.executable,'render_series.py'])
            data=json.loads(report.read_text()) if report.exists() else {}
            issues=data.get('issues',{})
            passed=result.returncode==0 and data.get('frames_checked',0)>0 and not issues
            attempts.append(dict(strategy=name,exit_code=result.returncode,issues=issues,passed=passed))
            history.write_text(json.dumps({'attempts':attempts,'numeric_pass':passed,'visual_approved':False},indent=2))
            if passed:return 0
        return 1
    finally:source.write_text(original)
if __name__=='__main__':sys.exit(main())
