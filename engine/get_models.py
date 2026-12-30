"""Downloads the two free voice models (about 1.1 GB) into models/ and checks each file against its known fingerprint.   python get_models.py"""
import hashlib, os, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); K = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"; C = "https://huggingface.co/ResembleAI/chatterbox-turbo-ONNX/resolve/d21799bd0354adb85e348b8a0442a8405110a2cf/"
F = {
    "chatterbox/config.json": "6b52ed838c3bc347ef519659d82fbd35b9ee805fc7a6da92fc46bc58dfa08770",
    "chatterbox/generation_config.json": "91d2e5ff0fd172d5e8ac4818ef8bcd9b9ee4f7e562831edc8cc3b3702e64f923",
    "chatterbox/onnx/conditional_decoder_q4.onnx": "dccb7a6cea3472dc7f7d070eeb70ade18e6327fb4ec61a3d62cf211bfed90ea2",
    "chatterbox/onnx/conditional_decoder_q4.onnx_data": "b5c5317e0b79a1a19dd3d5e2b2091ea06b15716716ab801a54eaeb906c6971ec",
    "chatterbox/onnx/embed_tokens_q4.onnx": "fd6ba1d22902e8f539d3dd6d7c1c44b98ebb4c84ebbb5e47fcb826ddcf667561",
    "chatterbox/onnx/embed_tokens_q4.onnx_data": "f54a51e234b509b64c3a03bb79e1149fba7e2eba6c2d9c222f18883379e1f5d8",
    "chatterbox/onnx/language_model_q4.onnx": "b39d03d3f8b943b9e60c6fce3fb41191dbc1df4589f913291db1e214eef669b1",
    "chatterbox/onnx/language_model_q4.onnx_data": "2c029dc0acf48752473d8c74c72b5ceaaad76b9886fe106eaf2022142d5b5d5e",
    "chatterbox/onnx/speech_encoder_q4.onnx": "37956c20b67bed85a0da4bc83509d67b5969a1b257d1c546516a5236a17ad71e",
    "chatterbox/onnx/speech_encoder_q4.onnx_data": "58956db217c6443e49c91bdd54d7cf76b4a243f225c748b7bf746459fc27bc7d",
    "chatterbox/preprocessor_config.json": "1c320b2eea5f45678d17d891d51c38467775091dbf26a074635ba5e98ede5950",
    "chatterbox/tokenizer.json": "3f04e34bea22f9144d1a19151154095bc9ce0430bf421304f5797e716288a906",
    "chatterbox/tokenizer_config.json": "0d637373c70a54c3c7202c0c12b40ff4f346c329960283f5a88031717d73c66f",
    "kokoro-v1.0.onnx": "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
for name, want in F.items():
    if "stock" in sys.argv and name.startswith("chatterbox/"): continue  # only the ready made voice
    p = f"{H}/models/{name}"
    if os.path.exists(p) and sha(p) == want: print("ok  ", name); continue
    os.makedirs(os.path.dirname(p), exist_ok=True); print("get ", name); urllib.request.urlretrieve(C + name.removeprefix("chatterbox/") if name.startswith("chatterbox/") else K + name, p + ".part")
    if sha(p + ".part") != want: os.remove(p + ".part"); raise SystemExit(f"WRONG FILE: {name} does not match its fingerprint, removed")
    os.replace(p + ".part", p)
print("all voice models ready")
