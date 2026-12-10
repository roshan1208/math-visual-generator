"""Voice audition: the proposed v3 hook in candidate voices, same text each."""
import asyncio
from pathlib import Path

import soundfile as sf

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
TEXT = ("Raise e to an imaginary power... and you get minus one. Exactly. "
        "It sounds impossible. But by the end of this, you'll see it couldn't be anything else.")
EDGE = ["en-US-AriaNeural", "en-US-AvaMultilingualNeural", "en-US-AndrewMultilingualNeural", "en-US-EmmaMultilingualNeural"]
KOKORO = ["af_heart", "am_michael", "af_bella"]


async def edge(voice, i):
    import edge_tts
    await edge_tts.Communicate(TEXT, voice=voice).save(str(HERE / f"{i}_edge_{voice.split('-')[2]}.mp3"))


def main():
    import truststore
    truststore.inject_into_ssl()
    for i, v in enumerate(EDGE, 1):
        asyncio.run(edge(v, i))
    from kokoro_onnx import Kokoro
    km = ROOT / "Longform_generator" / "models" / "kokoro"
    k = Kokoro(str(km / "kokoro-v1.0.onnx"), str(km / "voices-v1.0.bin"))
    for j, v in enumerate(KOKORO, len(EDGE) + 1):
        audio, sr = k.create(TEXT, voice=v, speed=1.0, lang="en-us")
        sf.write(HERE / f"{j}_kokoro_{v}.wav", audio, sr)
    print("\n".join(sorted(p.name for p in HERE.glob("[0-9]_*"))))


main()
