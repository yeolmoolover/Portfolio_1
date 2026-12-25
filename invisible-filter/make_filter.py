import torch,io,time,random,numpy as np,torch.nn.functional as F
from PIL import Image
from diffusers import AutoencoderKL
from transformers import CLIPModel
from skimage.metrics import structural_similarity as ssim
from skimage import data
torch.manual_seed(0);random.seed(0);N=256
Image.MAX_IMAGE_PIXELS=None
ims=[Image.open('ill.png').convert('RGB').crop((200,100,900,800)),Image.fromarray(data.astronaut())]
X=torch.stack([torch.from_numpy(np.array(i.resize((N,N),3))).permute(2,0,1).float()/255 for i in ims])
vae=AutoencoderKL.from_pretrained('stabilityai/sd-vae-ft-mse',use_safetensors=True).eval().requires_grad_(False)
enc=lambda v,x:v.encode(x*2-1).latent_dist.mean
def eot(x):
    if random.random()<.5:return x
    n=random.choice([128,160,192,224]);return F.interpolate(F.interpolate(x,(n,n),mode='bilinear',antialias=True),(N,N),mode='bicubic')
out={}
B=torch.cat([X,X]);eps=torch.tensor([4,4,8,8.]).view(4,1,1,1)/255
Z=enc(vae,X);Z=torch.cat([Z,Z]);d=(torch.rand_like(B)*2-1)*eps;t=time.time();T=36
for s in range(T):
    d.requires_grad_(True);l=((enc(vae,eot((B+d).clamp(0,1)))-Z)**2).mean((1,2,3));g,=torch.autograd.grad(l.sum(),d)
    with torch.no_grad():
        a=eps*(.25 if s<T*.6 else .1);d=torch.max(torch.min(d+a*g.sign(),eps),-eps);d=(B+d).clamp(0,1)-B
    if s%6==0:print(s,[round(v,3) for v in l.tolist()],round(time.time()-t),'s',flush=True)
q=lambda x:(x.clamp(0,1)*255).round()/255
adv=q(B+d);rnd=q(B+torch.sign(torch.rand_like(B)-.5)*eps)
torch.save((X,adv,rnd),'adv.pt')
