import torch,io,numpy as np,torch.nn.functional as F
from PIL import Image
from diffusers import AutoencoderKL
from transformers import CLIPModel
from skimage.metrics import structural_similarity as ssim
torch.set_grad_enabled(False)
X,adv,rnd=torch.load('adv.pt');N=256
ld=lambda r:AutoencoderKL.from_pretrained(r,use_safetensors=True).eval()
v1=ld('stabilityai/sd-vae-ft-mse');v2=ld('madebyollin/sdxl-vae-fp16-fix');cl=CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval()
enc=lambda v,x:v.encode(x*2-1).latent_dist.mean
def clip(x):
    m=torch.tensor([.481,.458,.408]).view(3,1,1);s=torch.tensor([.269,.261,.276]).view(3,1,1)
    y=cl.visual_projection(cl.vision_model(pixel_values=(F.interpolate(x,(224,224),mode='bicubic',antialias=True)-m)/s).pooler_output);return F.normalize(y,dim=-1)
np8=lambda x:(x.clamp(0,1)*255).round().byte().permute(0,2,3,1).numpy()
back=lambda a:torch.from_numpy(np.stack(a)).permute(0,3,1,2).float()/255
def jpg(x,q):
    o=[]
    for a in np8(x):b=io.BytesIO();Image.fromarray(a).save(b,'JPEG',quality=q);o.append(np.array(Image.open(b)))
    return back(o)
def rs(x,k):return F.interpolate(F.interpolate(x,scale_factor=k,mode='bicubic',antialias=True),(N,N),mode='bicubic').clamp(0,1)
def guided(x,r=2,e=.0016):
    b=lambda t:F.avg_pool2d(F.pad(t,(r,)*4,mode='reflect'),2*r+1,1);m=b(x);v=b(x*x)-m*m;a=v/(v+e);return b(a)*x+b(m*(1-a))
T={'none':lambda x:x,'jpeg75':lambda x:jpg(x,75),'jpeg50':lambda x:jpg(x,50),'resize50':lambda x:rs(x,.5),'sns(.6+q60)':lambda x:rs(jpg(rs(x,.6),60),1.),'denoise':guided,'vae-roundtrip':lambda x:(v1.decode(enc(v1,x)).sample/2+.5).clamp(0,1)}
def rel(v,a,b):za,zb=enc(v,a),enc(v,b);return ((zb-za).pow(2).mean((1,2,3))/za.var((1,2,3))).sqrt()
f=lambda t:' '.join(f'{x:.2f}' for x in t.tolist())
s=lambda a,b:np.array([ssim(p,q,channel_axis=2) for p,q in zip(np8(a),np8(b))])
B=torch.cat([X,X]);print('cols: illust e4, photo e4, illust e8, photo e8')
for n,x in(('ADV',adv),('RND',rnd)):
    print(n,'ssim',s(B,x).round(3))
    for k,t in T.items():print(f'  {k:14} SD-VAE {f(rel(v1,t(B),t(x)))} | SDXL {f(rel(v2,t(B),t(x)))}')
    print('  CLIP cos',f((clip(B)*clip(x)).sum(-1)))
rc=lambda x:(v1.decode(enc(v1,x)).sample/2+.5).clamp(0,1)
R0,R1,R2=rc(B),rc(adv),rc(rnd);print('recon ssim clean',s(B,R0).round(3),'adv',s(B,R1).round(3),'rnd',s(B,R2).round(3))
rows=[np.concatenate(list(np8(t)),1) for t in(B,adv,R1,R2)];im=Image.fromarray(np.concatenate(rows));im.save('grid.png')
