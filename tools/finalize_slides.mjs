// Optional local Artifact Tool finalizer, configured by environment variables.
import path from 'node:path';import fs from 'node:fs/promises';import {pathToFileURL} from 'node:url';
const root=path.resolve(import.meta.dirname,'..');const skill=process.env.PRESENTATION_SKILL_DIR;
if(!skill||!process.env.RUNTIME_PYTHON)throw new Error('Set PRESENTATION_SKILL_DIR and RUNTIME_PYTHON.');
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const build=path.join(root,'build');await fs.mkdir(build,{recursive:true});
await fs.copyFile(path.join(root,'peptide_dp/deliverables/presentation.pptx'),path.join(build,'candidate.pptx'));
const result=await finalizePresentation({workspaceDir:root,candidatePath:path.join(build,'candidate.pptx'),finalPath:path.join(build,`validated-${Date.now()}.pptx`),
 pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],
 requestedContentSlideCount:13,explicitTotalSlideCount:14,requiredNativeTableOwnerSlides:[],fontPolicy:{basis:'design',families:['Arial']},
 verifyArtifactToolImport:true,receiptPath:path.join(root,'peptide_dp/results',`receipt-${Date.now()}.json`)});
await fs.copyFile(result.finalPath,path.join(root,'peptide_dp/deliverables/presentation.pptx'));
await fs.copyFile(result.receiptPath,path.join(root,'peptide_dp/results/presentation_validation.json'));
await fs.unlink(result.receiptPath);
console.log('Validated editable deck:',result.finalPath);
