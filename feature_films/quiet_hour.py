"""Stage the private original-comedy episode in the runner's disposable forest2d copy."""
from pathlib import Path
import math

def install(daily):
    previous = daily.fact_visual
    def draw(c, sc, t, cues):
        anchors = previous(c, sc, t, cues)
        signal = sc.get('visual', {}).get('signal')
        if not signal:
            return anchors
        c.save()
        c.set_line_width(7)
        c.set_source_rgb(.32, .16, .07)
        if signal == 'cloth':
            c.move_to(0, 115)
            c.curve_to(110, 144, 230, 153, 370, 105)
            c.stroke()
            x, y, w, h = 65, 131, 153, 113
        else:
            x, w, h = 1080, 162, 95
            c.move_to(x, 570)
            c.line_to(x, 65)
            c.stroke()
            c.arc(x, 62, 11, 0, 2*math.pi)
            c.set_source_rgb(.99, .74, .21)
            c.fill()
            q = cues[0]
            f = max(0, min(1, (t-q['start'])/max(.3,q['end']-q['start'])))
            u = f*f*(3-2*f)
            y = 365 - 280*{'raise':u, 'lower':1-u, 'low':0}[signal]
        for i in range(40):
            a, b = i/40, (i+1)/40
            def wave(k):
                return k*(8*math.sin(8*k-4*t)+6*k)
            c.move_to(x+w*a, y+wave(a))
            c.line_to(x+w*b+1, y+wave(b))
            c.line_to(x+w*b+1, y+h+wave(b))
            c.line_to(x+w*a, y+h+wave(a))
            c.close_path()
            c.set_source_rgb(.83+.12*math.sin(8*a-4*t), .045, .09)
            c.fill()
        c.restore()
        return anchors
    daily.fact_visual = draw

def stage(file, replacements):
    path = Path(file)
    source = path.read_text()
    for before, after in replacements:
        if before not in source:
            raise RuntimeError(f'{file} changed: expected {before}')
        source = source.replace(before, after)
    compile(source, file, 'exec')
    path.write_text(source)

if __name__ == '__main__':
    stage('series_direction.py', [
        ("story['story_type']=='traditional_folktale'", "story['story_type']=='original_comedy' and story['id']=='andare-quiet-hour'"),
        ('ad.install()', 'ad.install()\n    import quiet_hour\n    quiet_hour.install(daily)')])
    stage('render_series.py', [('scale=3840:2160:flags=lanczos','scale=1280:720')])
    stage('finalize_series.py', [('3840','1280'),('2160','720'),('720p upscale from 720p','native 720p'),
        ('4K Cartoon','HD Cartoon'),('ප්‍රචලිත ශ්‍රී ලාංකික ජනකතාවක් ඇසුරෙන්','අන්දරේ චරිතය ඇසුරෙන්'),('ජනකතා මූලාශ්‍ර','නිර්මාණය')])
