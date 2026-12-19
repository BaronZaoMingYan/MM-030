from film import T,titles,lines
from pathlib import Path
import zipfile,subprocess as sp,sys
out=Path('../outputs')
def stamp(t):
 n=round(t*1000)
 return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
Path('captions.srt').write_text(''.join(f'{i+1}\n{stamp(T[i])} --> {stamp(T[i+1])}\n{a}\n\n' for i,a in enumerate(lines)),encoding='utf8')
Path('chapters.txt').write_text(';FFMETADATA1\ntitle=Student’s t  ·  视频插帧中的不确定性损失\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(T[i*2]*1000)}\nEND={round(T[i*2+2]*1000)}\ntitle={v}\n' for i,v in enumerate(titles)),encoding='utf8')
Path('README.txt').write_text('Windows 10/11，安装 Python 3、Pillow、NumPy。保留目录结构，在此目录运行 python film.py "FFmpeg的完整路径"。需要微软雅黑、Georgia、Bahnschrift 和 Consolas 字体。默认生成上级 outputs 下的 Student-t_VFI.mp4。运行 python finish.py "FFmpeg的完整路径" 添加章节并调整响度。字幕在 voice.txt 及 film.py 中，时间点在 times.json，mix.wav 为已混合音频。若更换语音，先替换 v0.wav 至 v23.wav（单声道 22050 Hz），再运行 python sound.py "FFmpeg的完整路径"。图像素材取自论文图 1、2、3、4、8。',encoding='utf-8-sig')
out.mkdir(exist_ok=True)
sp.run([sys.argv[1],'-loglevel','error','-y','-i',str(out/'Student-t_VFI.mp4'),'-i','mix.wav','-f','ffmetadata','-i','chapters.txt','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c:v','copy','-af','volume=5dB,alimiter=limit=0.88:level=0:latency=1','-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart','final.mp4'],check=True)
Path('final.mp4').replace(out/'Student-t_VFI.mp4')
with zipfile.ZipFile(out/'VFI_Animation_Source.zip','w',8) as z:
 for n in ['film.py','sound.py','finish.py','README.txt','mix.wav','times.json','voice.txt','chapters.txt','captions.srt','intro.png','r4.png','AB11.png','method.png','clean/fig/method2.png']+[f'v{i}.wav' for i in range(24)]:z.write(n)
