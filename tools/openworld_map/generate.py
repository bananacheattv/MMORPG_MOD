"""Usage: python generate.py --out <dossier-de-sortie-distinct>  (≈ 16 Go de RAM libre conseillés : le monde fait 1600×320×1600 blocs)."""
import argparse,time
from pathlib import Path
from world import World
from architecture import build_all
from nature import polish
from export_map import export, validate

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--no-export',action='store_true');args=p.parse_args()
    start=time.time();w=World(args.out)
    def stage(name,fn):
        t=time.time();fn();print(f'  [{name}] {time.time()-t:.0f} s',flush=True)
    stage('routes',w.plan_roads);stage('terrain',w.fill_terrain);stage('chaussées',w.finish_roads)
    stage('architecture',lambda:build_all(w));stage('nature',lambda:polish(w));stage('sauvegarde',w.save_arrays)
    if not args.no_export:export(w);validate(args.out)
    print(f'Terminé en {time.time()-start:.1f} secondes : {args.out}',flush=True)

if __name__=='__main__':main()
