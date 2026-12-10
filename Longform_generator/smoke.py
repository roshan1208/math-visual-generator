import yaml
from pathlib import Path
from dotenv import load_dotenv
from reel_generator import lf_render
def main():
    load_dotenv(".env")
    cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
    lf_render.render(Path("output/smoke/script.json"), cfg, Path("output/smoke/run"), limit=7, workers=3)
if __name__ == "__main__":
    main()
