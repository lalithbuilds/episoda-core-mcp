"""Render the README tool-call illustration. Requires Pillow and a monospace font."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import os
root=Path(__file__).resolve().parent
name='Episoda Core MCP'
accent='#64ecd2'
calls=['memory_save(content="Atlas uses Redis for caching")','memory_smart_search(query="Atlas")']
font=os.getenv("DEMO_FONT","/System/Library/Fonts/Menlo.ttc" if Path("/System/Library/Fonts/Menlo.ttc").exists() else "DejaVuSansMono.ttf")
frames=[]
times=[]
for k in range(2):
 for i in range(0,len(calls[k])+3,3):
  im=Image.new('RGB',(1100,420),'#0a0e18')
  d=ImageDraw.Draw(im)
  def label(x,y,s,size,color='#edf1ff'):
   d.text((x,y),s,font=ImageFont.truetype(font,size),fill=color)
  label(46,32,name,38,accent)
  label(792,50,'MCP  /  TOOL CALLS',21)
  d.line((48,102,1052,102),'#323a50',2)
  for j in range(k+1):
   y=129+115*j
   label(48,y,'0'+str(j+1),22,accent)
   t=calls[j] if j<k else calls[j][:i]
   label(110,y,t,23)
   if t==calls[j]:label(110,y+42,'Saved to local memory' if j==0 else 'Match   Atlas uses Redis for caching',22,accent)
   else:d.rectangle((110+d.textlength(t,font=ImageFont.truetype(font,23)),y+4,119+d.textlength(t,font=ImageFont.truetype(font,23)),y+29),accent)
  label(48,362,'@lalithbuilds    /    Illustrative workflow',18,'#abb8cf')
  frames.append(im)
  times.append((950 if k==0 else 3400) if i>=len(calls[k]) else 110)
frames[0].save(root/'demo.gif',save_all=True,append_images=frames[1:],duration=times,loop=0)
