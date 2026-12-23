# LUPEX rover reference model

The model depicts the deployed rover in the supplied three views. The external geometry includes an octagonal thermal-blanketed chassis, a tiled deck, equipment trays, four articulated crawlers, a two-leaf photovoltaic array, a stereo camera mast, instrument housings, and a sampling tower with a helical auger. Solar cells, busbars, gussets, hinge pins, fasteners, rollers, tread pads and cable conduits are modeled as solid geometry.

The model uses millimeters. The pictures establish proportions, so dimensions, hidden surfaces, material appearances and mechanical interfaces are estimates for a visual CAD reconstruction. The model depicts the rover in one pose. It is suitable for visual integration and reference layouts. Manufacturing dimensions and fits require engineering drawings.

The STEP file was reopened and checked as one part with 2,621 valid solid bodies. Its estimated envelope is 1,892 mm long × 2,542 mm wide × 3,130 mm high.

## Save as one SolidWorks part

1. Open `LUPEX_Rover.step` in SolidWorks via **File → Open**. Use the STEP import options before opening.
2. Disable **Import multiple bodies as parts** if your version offers it. If SolidWorks creates a linked 3D Interconnect feature and you want a self-contained imported part, disable 3D Interconnect in **Tools → Options → System Options → Import**, then reopen the STEP.
3. Verify the document is a Part and expand **Solid Bodies**. Use **File → Save As → SolidWorks Part (*.sldprt)**.

The STEP stores one part containing multiple solids and color attributes. SolidWorks editions and import settings can affect whether face and body appearances carry over. The saved part will have imported solid geometry. Use the included CadQuery source to regenerate or adjust the model dimensions.

## Files

- `LUPEX_Rover.step` contains the solid CAD geometry.
- The PNGs show the CAD geometry from an isometric view and a crop of the lower rover.
- `build_lupex.py` generates the model and was run with CadQuery 2.7.
