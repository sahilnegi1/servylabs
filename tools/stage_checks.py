"""Prepare a disposable QA directory without changing the public site."""
from pathlib import Path
from shutil import copyfile,copytree
from export_offline import export
ROOT = Path(__file__).resolve().parents[1]
def stage(destination):
    copytree(ROOT/'dist', destination)
    export(destination / '_offline')
    qa = destination / '_qa'
    qa.mkdir()
    for name in ['browser.html','browser.js']:
        copyfile(ROOT/'tests'/name, qa/name)
