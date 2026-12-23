"""Reopen STEP through OCCT and verify subassembly structure and placements."""
import json
from pathlib import Path
import cadquery as cq
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool

root_path = Path(__file__).resolve().parent
manifest = json.loads((root_path/'assembly_manifest.json').read_text())
doc = TDocStd_Document(TCollection_ExtendedString('LUNA verification'))
reader = STEPCAFControl_Reader()
assert reader.ReadFile(str(root_path/'LUNA_Tracked_Prototype.step')) == IFSelect_RetDone
assert reader.Transfer(doc)
tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
roots = TDF_LabelSequence()
tool.GetFreeShapes(roots)
assert roots.Length() == 1
root = roots.Value(1)

def children(label):
    result=TDF_LabelSequence()
    XCAFDoc_ShapeTool.GetComponents_s(label,result,False)
    return [result.Value(i) for i in range(1,result.Length()+1)]

def target(label):
    referred=TDF_Label()
    return referred if XCAFDoc_ShapeTool.GetReferredShape_s(label,referred) else label

branches=children(root)
assert len(branches)==len(manifest['groups']),len(branches)
count=sum(len(children(target(branch))) for branch in branches)
assert count==manifest['instance_count'],count
geom=cq.Shape.cast(XCAFDoc_ShapeTool.GetShape_s(root))
bb=geom.BoundingBox()
assert all(abs(a-b)<.1 for a,b in zip((bb.xlen,bb.ylen,bb.zlen),manifest['envelope']))
for meta in manifest['parts'].values():
    solid=cq.importers.importStep(str(root_path/meta['file'])).val()
    assert solid.isValid(),meta['file']
assert sum(i['name']=='Top_mount_motor' for g in manifest['groups'].values() for i in g)==4
print(f'STEP reopened: one root, {len(branches)} subassemblies, {count} occurrences, {len(manifest["parts"])} valid STEP part files.')
print(f'Envelope measured on import: {bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f} mm.')
