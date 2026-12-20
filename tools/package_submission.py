"""Create a compact, portable source ZIP and verify it after clean extraction."""
import hashlib,json,shutil,subprocess,sys,uuid,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'submission';OUT.mkdir(exist_ok=True)
EXCLUDED={'.git','.venv','__pycache__','build','submission','.codex','.agents','.aws','raw','.cache'}

def included(path):
    rel=path.relative_to(ROOT)
    if rel.as_posix()=='submission/Peptide_Sequencing_Presentation.html':return True
    return not any(part in EXCLUDED for part in rel.parts) and not path.name.startswith('dataset.jsonl') and path.name!='training_log.txt' and path.suffix not in ('.pyc','.pyo','.tmp')

def package():
    archive=OUT/'source_code.zip';files=sorted(p for p in ROOT.rglob('*') if p.is_file() and included(p))
    # No credentials, environment files or unexpectedly large individual assets.
    for p in files:
        if p.name.startswith('.env') or p.stat().st_size>5_000_000:raise ValueError('Unexpected package file: '+str(p))
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in files:z.write(p,p.relative_to(ROOT).as_posix())
    check=ROOT/'build'/('package-check-'+uuid.uuid4().hex[:10]);check.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise RuntimeError('ZIP integrity check failed')
        if any(Path(n).is_absolute() or '..' in Path(n).parts for n in z.namelist()):raise ValueError('Unsafe ZIP entry')
        z.extractall(check)
        for p in files:
            rel=p.relative_to(ROOT)
            if (check/rel).read_bytes()!=p.read_bytes():raise RuntimeError('Extracted byte mismatch: '+str(rel))
    commands=[['-S','-m','peptide_dp.run_all_checks'],
              ['-S','main.py','--file','peptide_dp/data/demo_clean.json','--delta','.1','--algo','scored','--confidence'],
              ['-S','main.py','--file','peptide_dp/data/demo_real.json','--delta','.1','--algo','scored','--confidence']]
    runs=[]
    for args in commands:
        run=subprocess.run([sys.executable,'-B']+args,cwd=check,capture_output=True,text=True,timeout=120)
        runs.append({'command':'python -B '+' '.join(args),'returncode':run.returncode,'output':run.stdout+run.stderr})
        if run.returncode:raise RuntimeError('Clean extraction command failed: '+runs[-1]['output'])
    result={'archive':'submission/source_code.zip','sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
            'bytes':archive.stat().st_size,'files':len(files),'zip_crc':'PASS','extracted_bytes':'PASS',
            'clean_directory_execution':'PASS','site_packages_disabled':True,'commands':runs,
            'excluded':'Git, virtual environments, caches, raw datasets, synthetic feature rows, drafts and obsolete logs'}
    (OUT/'package_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    for name in ('peptide_sequencing_report.pdf','presentation.pdf','presentation.pptx'):
        shutil.copyfile(ROOT/'peptide_dp'/'deliverables'/name,OUT/name)
    for name in ('README.md','FINAL_AUDIT.md','PROJECT_GUIDE.md','DISCUSSION_QA.md','DEMO_GUIDE.md','PRESENTATION_GUIDE.md','GUI_GUIDE.md','INTEGRATION_REPORT.md','AI_HANDOFF.md','DATA_MANIFEST.md','SOURCE_MAP.md'):
        if (ROOT/name).exists():shutil.copyfile(ROOT/name,OUT/name)
    print({k:v for k,v in result.items() if k!='commands'});return result

if __name__=='__main__':package()
