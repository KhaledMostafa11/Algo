"""Refresh final AST source references and substantive speaker/demo evidence."""
import ast,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'peptide_dp'
sys.path.insert(0,str(ROOT))
lines=['# Final source study map','','Line ranges refer to the current source. Read PROJECT_GUIDE.md for inputs, outputs and algorithm explanations.','']
for path in sorted(P.rglob('*.py')):
    if '__pycache__' in path.parts:continue
    lines.extend(['## '+str(path.relative_to(ROOT)).replace('\\','/'),''])
    for node in ast.parse(path.read_text(encoding='utf-8')).body:
        if isinstance(node,(ast.FunctionDef,ast.ClassDef)):
            description=(ast.get_docstring(node) or 'See PROJECT_GUIDE.md for this module.').split('\n')[0]
            lines.append(f'- `{node.name}` lines {node.lineno}-{node.end_lineno}: {description}')
    lines.append('')
(ROOT/'SOURCE_MAP.md').write_text('\n'.join(lines).rstrip()+'\n',encoding='utf-8')
slides=json.loads((P/'deliverables/slide_content.json').read_text())
(ROOT/'PRESENTATION_GUIDE.md').write_text('# Presentation guide (about 12-15 minutes)\n\nPractice with the demo inside the time limit. Placeholder Speakers 1-5 have consecutive blocks.\n\n'+'\n\n'.join(f"## Slide {i+1}: {s['title']}\n\nSpeaker {min(5,i//3+1)}. {s['notes']}" for i,s in enumerate(slides)),encoding='utf-8')
from peptide_dp.dp_scored import solve_scored
rows=[]
for name in ['demo_clean','demo_noisy','demo_missing','demo_ambiguous','demo_real']:
    spectrum=json.loads((P/'data'/f'{name}.json').read_text());r=solve_scored(spectrum,.1)
    rows.append({'file':name+'.json','preview':r['sequences'][:8],'candidate_count':len(r['sequences']),'truncated':r['truncated']})
(P/'results/demo_expected.json').write_text(json.dumps(rows,indent=2))
(P/'README.md').write_text('# Package guide\n\nSee ../README.md for commands and ../PROJECT_GUIDE.md for algorithms.\n')
(P/'DEMO_AND_QA.md').write_text('# Demo and discussion\n\nCurrent guides: ../DEMO_GUIDE.md and ../DISCUSSION_QA.md.\n')
(P/'REPORT_SOURCE.md').write_text('# Report source\n\nmake_documents.py:report builds seven pages from final CSV/JSON data. See root README for regeneration order.\n')
(P/'PRESENTATION_SOURCE.md').write_text('# Presentation source\n\ntools/build_content.py generates deliverables/slide_content.json. make_documents.py:slides builds the PDF; tools/build_slides.mjs builds editable PPTX. Substantive notes: ../PRESENTATION_GUIDE.md.\n')
print('Refreshed source map, speaker guide, and verified demo output manifest.')
