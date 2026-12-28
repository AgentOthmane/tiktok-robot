# Peintures 9:16 avec SDXL 1.0 + SDXL-Lightning (8 pas), sur processeur.
import gc, time, torch
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
STYLE = ("oil painting, muted desaturated colors, soft overcast light, cinematic composition, "
         "painterly brush strokes, atmospheric, highly detailed, ")
NEG = ""
IMAGES = {
    "0-couverture": "a dark wall of locked filing cabinets and a single classified folder under a lamp, a silhouette of an industrial city behind a window",
    "1-tchernobyl": "a nuclear power plant with a red and white chimney under a heavy sky, an abandoned Soviet ferris wheel in the foreground",
    "2-kychtym": "an empty Russian rural village with wooden houses in the Ural mountains, a distant grey smoke cloud, closed gate and barbed wire",
    "3-famine": "cracked dry empty rice fields in rural China, a lone peasant seen from behind, an empty bowl on the ground, 1960",
    "4-minamata": "a Japanese fishing village bay, wooden boats and nets, a chemical factory with smoking pipes across the dark water, 1950s",
}
t0 = time.time()
def note(s):
    print(s, flush=True)
    open("carrousel-test/resultat.txt", "a").write(s + "\n")

args = dict(torch_dtype=torch.float32, variant="fp16", use_safetensors=True)
text = StableDiffusionXLPipeline.from_pretrained(BASE, unet=None, vae=None, **args)
embeds = {k: text.encode_prompt(STYLE + p, do_classifier_free_guidance=False) for k, p in IMAGES.items()}
del text; gc.collect()
pipe = StableDiffusionXLPipeline.from_pretrained(BASE, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, **args)
pipe.load_lora_weights("ByteDance/SDXL-Lightning", weight_name="sdxl_lightning_8step_lora.safetensors")
pipe.fuse_lora()
pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
pipe.vae.enable_tiling()
note(f"chargement {time.time()-t0:.0f} s")
for i, (name, (pe, _, pooled, _)) in enumerate(embeds.items()):
    t = time.time()
    img = pipe(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=768, height=1344, num_inference_steps=8,
               guidance_scale=0, generator=torch.Generator().manual_seed(100 + i)).images[0]
    img.save(f"carrousel-test/{name}.jpg", quality=92)
    note(f"{name}: {time.time()-t:.0f} s")
