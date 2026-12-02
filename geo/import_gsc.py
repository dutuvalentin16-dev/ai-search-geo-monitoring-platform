"""Private local CSV normalization; never calls the public renderer."""
import argparse,json
from pathlib import Path
from .pipeline import normalize_gsc

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv',type=Path);parser.add_argument('--dimension',choices=['date','page','country','device'],required=True)
    parser.add_argument('--surface',choices=['search_ai','discover_ai'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.surface=='discover_ai' and args.dimension=='device':parser.error('Device is not a documented Discover AI dimension')
    root=Path(__file__).resolve().parents[1]
    target=args.output.resolve(); private=(root/'private').resolve()
    if not target.is_relative_to(private):parser.error('Output must be under the ignored private/ directory')
    rows=normalize_gsc(args.csv.read_text(encoding='utf-8-sig'),args.dimension)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps({'mode':'private import','surface':args.surface,'dimension':args.dimension,'rows':rows},indent=2)+'\n')
    print(f'Normalized {len(rows)} rows; kept in private/ only.')
if __name__=='__main__':main()
