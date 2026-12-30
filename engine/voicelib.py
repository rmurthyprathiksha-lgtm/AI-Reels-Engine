"""Two voices behind one call: a copy of the owner's voice (Chatterbox Turbo) or a stock one (Kokoro)."""
import json, os
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SR = 24000

def recording():
    """The newest prepared recording, or None. prepare_voice.py writes it."""
    p = f"{ROOT}/voice/prepared/reference.wav"
    return p if os.path.exists(p) else None

def session(path, threads):
    import onnxruntime as ort
    so = ort.SessionOptions(); so.intra_op_num_threads = threads; so.inter_op_num_threads = 1; so.log_severity_level = 3
    so.add_session_config_entry("session.intra_op.allow_spinning", "0")
    return ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])

class Stock:
    def __init__(self, threads=3, voice="af_heart", speed=1.08):
        from kokoro_onnx import Kokoro
        self.k = Kokoro.from_session(session(f"{HERE}/models/kokoro-v1.0.onnx", threads), f"{HERE}/models/voices-v1.0.bin"); self.v, self.s = voice, speed
    def say(self, text, take=0): return self.k.create(text, voice=self.v, speed=self.s, lang="en-us")[0]

class Clone:
    START, STOP, SILENCE = 6561, 6562, 4299
    def __init__(self, ref, threads=4):
        from tokenizers import Tokenizer
        d = f"{HERE}/models/chatterbox"; self.tok = Tokenizer.from_file(f"{d}/tokenizer.json")
        self.emb, self.lm, self.dec = (session(f"{d}/onnx/{n}_q4.onnx", threads) for n in ("embed_tokens", "language_model", "conditional_decoder"))
        c = ref + ".npz"
        if not os.path.exists(c) or os.path.getmtime(c) < os.path.getmtime(ref):
            w, sr = sf.read(ref, dtype="float32"); assert sr == SR and w.ndim == 1, "run prepare_voice.py first"
            out = session(f"{d}/onnx/speech_encoder_q4.onnx", threads).run(None, {"audio_values": w[None]})
            tmp = f"{c}.{os.getpid()}.npz"; np.savez(tmp, *out); os.replace(tmp, c)
        z = np.load(c); self.cond, self.ptok, self.spk, self.feat = (z[f"arr_{i}"] for i in range(4))
    def say(self, text, take=0):
        rng = np.random.default_rng(1000 + take); ids = np.array([self.tok.encode(text).ids], np.int64); gen = [self.START]
        past = {i.name: np.zeros((1, 16, 0, 64), np.float16 if "16" in i.type else np.float32) for i in self.lm.get_inputs() if "past_key" in i.name}
        x = np.concatenate([self.cond, self.emb.run(None, {"input_ids": ids})[0]], 1); n = x.shape[1]; pos = np.arange(n)[None]
        limit = 60 + 14 * len(text) // 5 * 2
        for _ in range(min(1000, limit)):
            lo, *pres = self.lm.run(None, {"inputs_embeds": x, "attention_mask": np.ones((1, n), np.int64), "position_ids": pos, **past})
            s = lo[0, -1].astype(np.float64); u = np.unique(gen); s[u] = np.where(s[u] < 0, s[u] * 1.2, s[u] / 1.2)
            s /= .7; top = np.argpartition(s, -40)[-40:]; p = np.exp(s[top] - s[top].max()); p /= p.sum(); o = np.argsort(-p); keep = o[: int(np.searchsorted(np.cumsum(p[o]), .95)) + 1]
            t = int(top[rng.choice(keep, p=p[keep] / p[keep].sum())])
            if t == self.STOP: break
            gen.append(t); n += 1; pos = np.array([[n - 1]]); x = self.emb.run(None, {"input_ids": np.array([[t]], np.int64)})[0]; past = dict(zip(past, pres))
        toks = np.concatenate([self.ptok, np.array([[g for g in gen[1:] if g < self.START]], np.int64), np.full((1, 3), self.SILENCE)], 1).astype(np.int64)
        return self.dec.run(None, {"speech_tokens": toks, "speaker_embeddings": self.spk, "speaker_features": self.feat})[0].squeeze()

def choose(threads=3):
    r = recording(); return ("mine", Clone(r, threads)) if r else ("stock", Stock(threads))
def name(): return "mine" if recording() else "stock"
