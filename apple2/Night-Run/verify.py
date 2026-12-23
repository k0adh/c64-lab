"""Check a batch of display captures against the BASIC car trajectory."""
import subprocess, sys, math
import numpy as np
def command(args):return subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error']+args)
def seq(start,frames):
    b=command(['-start_number',str(start),'-i','frames/f%02d.png','-frames:v',str(frames),'-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(b,dtype='uint8').reshape((-1,192,1128,3))
def report(start,n):
    src=seq(start,n)
    print(f'From {start:02d}   {len(src)} frames')
    assert len(src)==n
    allx=[]
    assert len({frame.tobytes() for frame in src})==n
    for idx,frame in enumerate(src):
        f=(start+idx)%32
        x=(140+2*math.floor(.5+8*math.sin(f*.19634954)))*4
        v=131+math.floor(.5+.68*math.sin(f*.78539816))
        patch=frame[v+19,x-175:x+176,:].astype(float)
        white=np.where(np.min(patch,axis=1)>198)[0]
        if len(white)<250:
            print('Invalid bumper',f,x,v,len(white))
            raise SystemExit(1)
        center=(white[-1]+white[0])/2
        assert abs(center-175)<14,(idx,center,f)
        allx.append(round((center+x-175)/4))
        # The last part plotted by the car routine is the 42 plate.
        plate=frame[v+21:v+27,x-26:x+27,:].astype(float)
        assert np.mean(plate)>40
    print('Car x values',allx)
    return src
if len(sys.argv)>1:report(int(sys.argv[1]),int(sys.argv[2]))
else:
    a=report(0,32)
    b=report(32,32)
    assert np.array_equal(a[:,108:],b[:,108:]),'Mismatch in dusk/night road alignment'
    print('All 64 complete and unique. Road aligns perfectly across the scene changes.')
