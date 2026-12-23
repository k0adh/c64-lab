import json, subprocess as sp, sys
from pathlib import Path
import numpy as np
D=Path(sys.argv[1]) if len(sys.argv)>1 else Path('exports')
def run(*args):return sp.check_output(list(map(str,args)))
def takes(path,ext):
    streams=json.loads(run('ffprobe','-loglevel','error','-count_frames','-show_streams','-show_format','-of','json',path))
    v=next(s for s in streams['streams'] if s['codec_type']=='video')
    a=next(s for s in streams['streams'] if s['codec_type']=='audio')
    print(path.name,','.join(str(v[k]) for k in ['codec_name','width','height','sample_aspect_ratio','display_aspect_ratio','field_order','r_frame_rate','nb_read_frames','duration','color_space']),a['codec_name'],a['sample_rate'],a['channels'])
    assert v['display_aspect_ratio']=='4:3' and a['channels']==2 and a['sample_rate']=='48000'
    assert abs(float(v['duration'])-16.016)<.01
    if ext=='mpg':
        assert (v['width'],v['height'])==(720,480) and v['field_order']=='tt' and v['r_frame_rate']=='30000/1001' and v['nb_read_frames']=='480'
        assert v['color_space']=='smpte170m'
        assert a['codec_name']=='ac3'
        pts=run('ffprobe','-v','error','-select_streams','a:0','-show_entries','packet=pts','-of','csv=p=0',path)
        # Each AC-3 packet contains 1536 samples at 48 kHz, exactly 2880 ticks.
        packet_times=[int(x) for x in pts.splitlines()]
        assert a['time_base']=='1/90000' and len(packet_times)==501
        assert np.all(np.diff(packet_times)==2880), 'Discontinuous audio timestamps'
        print('All 501 AC-3 packets are spaced 32 ms apart.')
        mode='separatefields,scale=180:120:flags=area,format=gray'
    else:
        assert (v['width'],v['height'])==(1200,900) and v['field_order']=='progressive' and v['r_frame_rate']=='60000/1001' and v['nb_read_frames']=='960'
        mode='scale=180:120:flags=area,format=gray'
    buf=run('ffmpeg','-v','error','-xerror','-threads','4','-i',path,'-map','0:v:0','-vf',mode,'-fps_mode','passthrough','-f','rawvideo','-')
    frames=np.frombuffer(buf,dtype='uint8').reshape((-1,120,180))
    assert len(frames)==960
    assert frames.mean((1,2)).min()>9
    sound=np.frombuffer(run('ffmpeg','-v','error','-xerror','-i',path,'-map','0:a:0','-f','f32le','-'),dtype=np.float32)
    print('decoded seconds',len(sound)/96000,'audio peak',abs(sound).max(),'video brightness',frames.mean().round(2))
    assert 16<=len(sound)/96000<16.08 and .25<abs(sound).max()<.999
    return frames
p=takes(D/'Night-Run.mp4','mp4')
i=takes(D/'Night-Run-NTSC.mpg','mpg')
p=p[:,65:115].astype(np.float32)
i=i[:,65:115].astype(np.float32)
e=np.arange(5,960,5)
def diff(a,b):return np.abs(a-b).mean()
# Compare every decoded scene-step with the progressive reference and shifted field order.
print('Matched fields / one early / one late:',diff(i[e],p[e]),diff(i[e],p[e-1]),diff(i[e-1],p[e]))
assert diff(i[e],p[e])<diff(i[e],p[e-1]) and diff(i[e-1],p[e-1])<diff(i[e-1],p[e])
print('Both files decode completely, with matching field order and sound.')
