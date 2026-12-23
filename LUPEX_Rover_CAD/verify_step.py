"""Reopen the STEP file and verify one root containing solid geometry."""
from pathlib import Path

from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
import cadquery as cq

path = Path(__file__).resolve().parent
document = TDocStd_Document(TCollection_ExtendedString('Validation'))
reader = STEPCAFControl_Reader()
assert reader.ReadFile(str(path/'LUPEX_Rover.step')) == IFSelect_RetDone
assert reader.Transfer(document)
tool = XCAFDoc_DocumentTool.ShapeTool_s(document.Main())
roots = TDF_LabelSequence()
tool.GetFreeShapes(roots)
assert roots.Length() == 1, roots.Length()
shape = cq.Shape.cast(XCAFDoc_ShapeTool.GetShape_s(roots.Value(1)))
solids = shape.Solids()
assert solids and all(s.isValid() for s in solids)
bbox = shape.BoundingBox()
print(f'1 STEP root, {len(solids)} valid solids')
print(f'{bbox.xlen:.0f} mm long × {bbox.ylen:.0f} mm wide × {bbox.zlen:.0f} mm high')
