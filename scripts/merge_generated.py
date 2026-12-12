"""Merge only validated, allowlisted complete asset pairs; preserve old files on failure."""
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET
from validate_profile import validate_svg
GROUPS={'analytics':['overview','activity','streak','languages','engagement'], 'contributions':['pacman','snake','calendar'], 'summary':['repos-per-language','productive-time'], 'metrics':['habits']}
def merge(source,destination):
    count=0
    for folder,names in GROUPS.items():
        for name in names:
            paths=[source/folder/f'{name}-{t}.svg' for t in ['light','dark']]
            if not all(p.is_file() for p in paths): continue
            try:
                for path in paths: validate_svg(path)
            except (ValueError,AssertionError,ET.ParseError) as error:
                print(f'Preserving previous {folder}/{name}: validation failed ({type(error).__name__})');continue
            for path in paths:
                target=destination/path.relative_to(source);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
            count+=2
    print(f'Merged {count} validated SVGs')
    return count
if __name__=='__main__': merge(Path(sys.argv[1]),Path(sys.argv[2]))
