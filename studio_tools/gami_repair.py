"""Run the Gami preview with all scene openings, dialogue and route beats.
Never delete requested movements to obtain a false numerical pass."""
import json,os,subprocess,sys
from pathlib import Path
def main():
    report=Path('feature_output/gami_quality.json')
    history=Path('gami_repair_history.json')
    renderer=Path('render_series.py')
    source=renderer.read_text()
    try:
        if os.environ.get('SERIES_SHORT_SAMPLE')=='1':
            before='picks=[(0,0),(0,1),(1,0)]'
            after="picks=sorted({(i,j) for i,sc in enumerate(scenes) for j in (set(range(min(3 if sc.get('gami_location') in ('field','tea_shop') else 2,len(sc['rows'])))) | {r['line'] for r in sc.get('gami_routes',[])})})"
            after+="\n  if all(s.get('full_episode') for s in scenes):picks=[(i,j) for i,s in enumerate(scenes) for j in range(len(s['rows']))]"
            if before not in source:raise RuntimeError('Pinned preview selector changed')
            renderer.write_text(source.replace(before,after))
        report.unlink(missing_ok=True)
        result=subprocess.run([sys.executable,'render_series.py'])
        data=json.loads(report.read_text()) if report.exists() else {}
        issues=data.get('issues',{})
        passed=result.returncode==0 and data.get('frames_checked',0)>0 and not issues
        history.write_text(json.dumps({'attempts':[dict(strategy='original_rigs_and_layout',exit_code=result.returncode,issues=issues,passed=passed)],'numeric_pass':passed,'visual_approved':False},indent=2))
        if passed and os.environ.get('SERIES_SHORT_SAMPLE')=='1':
            from gami_cast import turnaround
            turnaround(Path('feature_output/gami-turnaround.mp4'))
        return 0 if passed else 1
    finally:renderer.write_text(source)
if __name__=='__main__':sys.exit(main())
