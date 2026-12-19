"""Extract the matching skateboard predictions and parameter maps for the film.
Run with the local vfimamba environment if motion inputs need to be regenerated.
"""
from pathlib import Path
import shutil
import sys
import cv2 as cv
import numpy as np
import torch
import torch.nn.functional as F

WORK = Path(__file__).resolve().parent
MOTION = WORK / 'motion'
ROOT = WORK.parents[2]
RUN = ROOT / 'methods/ours-RIFE-student/outputs/snufilm_target25.8_native'
sys.path.insert(0,str(RUN/'source'))
from model.IFNet import IFNet
from model.student_t import StatisticsHead

@torch.inference_mode()
def extract():
    torch.backends.cudnn.benchmark = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    files = (ROOT/'datasets/snufilm-test/SNU-FILM-L/top-half-motion-sufficiency_test-extreme.txt').read_text().splitlines()[133].split()
    for name, path in zip(('384','gt','400'),files):
        assert np.array_equal(cv.imread(str(MOTION/(name+'.png'))),cv.imread(path))
    target = cv.imread(str(MOTION/'pred.png'))
    assert np.array_equal(target,cv.imread(str(RUN/'C_student_t/best_evaluation/predictions/0133.png')))
    checkpoint = torch.load(RUN/'C_student_t/best.pt',map_location='cpu',weights_only=True)
    net = IFNet().cuda().eval()
    net.load_state_dict({k.removeprefix('module.'):v for k,v in checkpoint['model'].items()})
    heads = StatisticsHead().cuda().eval()
    heads.load_state_dict(checkpoint['head'])
    h,w = target.shape[:2]
    x = np.concatenate([cv.imread(files[i]) for i in (0,2)],axis=-1)
    x = torch.from_numpy(x.transpose(2,0,1).copy()).unsqueeze(0).cuda().float()/255
    inputs = F.pad(x,(0,-w%32,0,-h%32),mode='replicate')
    out = net(inputs,scale=[8,4,2],return_features=True)
    output = out[2][2][0,:,:h,:w].permute(1,2,0).cpu().numpy()
    predicted = (output*255).round().clip(0,255).astype(np.uint8)
    print('Pixels differing from saved prediction:',np.count_nonzero(np.any(predicted!=target,axis=2)))
    assert np.abs(predicted.astype(int)-target).max()<=1 and np.mean(predicted!=target)<.001
    theta,nu = heads(out[6],(inputs.shape[2]//16,inputs.shape[3]//16))
    # The local model returns the square root of the paper's scatter parameter.
    np.savez_compressed(MOTION/'skater-heads.npz',theta=theta[0,:h//16,:w//16].cpu().numpy()**2,
                        nu=nu[0,:h//16,:w//16].cpu().numpy())
    shutil.copyfile(RUN/'pretrained/predictions/0133.png',MOTION/'before.png')
    shutil.copyfile(ROOT/'results-SNU-FILM-L-extreme/ECCV2022-RIFE/predictions/YouTube_test/0012/00392.png',MOTION/'rife.png')

if __name__=='__main__':
    extract()

