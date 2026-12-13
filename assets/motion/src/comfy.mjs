// Animates a project's Blender still with the local ComfyUI (Wan 2.2 TI2V 5B, image to video). Prompts: comfy-prompts.json.
// Tried for the card loops on 2026-12 (runs listed in comfy-prompts.json); not used: the Blender loops (projects3d.py) ship instead.
// Usage: node assets/motion/src/comfy.mjs OUT_DIR id[,id] [dark,light] [seed=N] [length=N] [steps=N]
// Writes OUT_DIR/<id>-<theme>-s<seed>/NNN.png. ComfyUI must be running on 127.0.0.1:8188.
import { readFile, writeFile, mkdir } from "node:fs/promises";

const HOST = "http://127.0.0.1:8188";
const cfg = JSON.parse(await readFile(new URL("comfy-prompts.json", import.meta.url), "utf8"));
const [out, ids, themes = "dark,light", ...over] = process.argv.slice(2);
const s = { ...cfg.settings, ...Object.fromEntries(over.map((a) => a.split("=")).map(([k, v]) => [k, Number(v)])) };

const api = async (path, init) => {
  const res = await fetch(HOST + path, init);
  if (!res.ok) throw new Error(`${path}: ${res.status} ${await res.text()}`);
  return res;
};

async function upload(id, theme) {
  const form = new FormData();
  form.append("image", new Blob([await readFile(new URL(`../d3-${id}-poster-${theme}.jpg`, import.meta.url))]), `${id}-${theme}.jpg`);
  form.append("subfolder", "portfolio");
  form.append("overwrite", "true");
  const { name, subfolder } = await (await api("/upload/image", { method: "POST", body: form })).json();
  return `${subfolder}/${name}`;
}

const graph = (id, theme, image) => {
  const node = (class_type, inputs) => ({ class_type, inputs });
  return {
    model: node("UNETLoader", { unet_name: "wan2.2_ti2v_5B_fp16.safetensors", weight_dtype: "default" }),
    clip: node("CLIPLoader", { clip_name: "umt5_xxl_fp8_e4m3fn_scaled.safetensors", type: "wan" }),
    vae: node("VAELoader", { vae_name: "wan2.2_vae.safetensors" }),
    pos: node("CLIPTextEncode", { clip: ["clip", 0], text: `${cfg.motion[id]} ${cfg.style[theme]}` }),
    neg: node("CLIPTextEncode", { clip: ["clip", 0], text: cfg.negative }),
    image: node("LoadImage", { image }),
    latent: node("Wan22ImageToVideoLatent", { vae: ["vae", 0], width: s.width, height: s.height, length: s.length, batch_size: 1, start_image: ["image", 0] }),
    shifted: node("ModelSamplingSD3", { model: ["model", 0], shift: s.shift }),
    sample: node("KSampler", { model: ["shifted", 0], positive: ["pos", 0], negative: ["neg", 0], latent_image: ["latent", 0], seed: s.seed, steps: s.steps, cfg: s.cfg, sampler_name: s.sampler, scheduler: s.scheduler, denoise: 1 }),
    decode: node("VAEDecodeTiled", { samples: ["sample", 0], vae: ["vae", 0], tile_size: 512, overlap: 64, temporal_size: 64, temporal_overlap: 8 }),
    save: node("SaveImage", { images: ["decode", 0], filename_prefix: `portfolio/${id}-${theme}` })
  };
};

for (const id of ids.split(",")) {
  for (const theme of themes.split(",")) {
    const started = Date.now();
    const body = JSON.stringify({ prompt: graph(id, theme, await upload(id, theme)) });
    const { prompt_id } = await (await api("/prompt", { method: "POST", headers: { "content-type": "application/json" }, body })).json();
    let done;
    while (!done) {
      await new Promise((r) => setTimeout(r, 5000));
      done = (await (await api(`/history/${prompt_id}`)).json())[prompt_id];
    }
    if (done.status.status_str !== "success") throw new Error(`${id}-${theme}: ${JSON.stringify(done.status.messages.at(-1))}`);
    const dir = `${out}/${id}-${theme}-s${s.seed}`;
    await mkdir(dir, { recursive: true });
    for (const [i, f] of done.outputs.save.images.entries()) {
      const res = await api(`/view?${new URLSearchParams({ filename: f.filename, subfolder: f.subfolder, type: f.type })}`);
      await writeFile(`${dir}/${String(i).padStart(3, "0")}.png`, Buffer.from(await res.arrayBuffer()));
    }
    console.log(`${id}-${theme} seed ${s.seed}: ${done.outputs.save.images.length} frames in ${Math.round((Date.now() - started) / 1000)} s`);
  }
}
