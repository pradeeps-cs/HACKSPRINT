# LunaNav-X: combined synthetic and real lunar image dataset

This archive combines the previously delivered 7,200 synthetic MLP samples
with 80 real lunar mission images and synthetic depth PNG exports for
computer-vision experimentation. It is intended as a small educational
research starter collection (not a complete or flight-qualified dataset).

## Contents
- synthetic/LunaNav-X_Datasets/: the exact original ZIP contents, including
  1,800 training, 300 validation, 300 test records for each of the three MLPs.
  CSV + NPZ data, generation and validation scripts, feature documentation.
- synthetic/synthetic_depth_png/: 2,400 losslessly stored 16-bit metric depth
  images, exported from the corresponding synthetic NPZ arrays. 1 PNG =
  1 existing synthetic depth frame, not another independent training sample.
  Values 150–12000 are millimeters; 0 denotes an invalid reading.
  manifest.csv maps PNGs to the exact synthetic labels and sample IDs. This
  PNG representation collapses invalid NaN, zero and out-of-range returns
  into zero; refer to the original NPZ for the original invalid values.
- real_mission_images/: 80 verified JPEG files arranged by agency and image
  type; image_manifest.csv and image_manifest.json give source pages,
  download URLs, mission, original dimensions, credits, rights, hashes,
  proposed image-level tags and usage limitations.
- summary.json: counts; this README: interpretation and usage guidance.

## Real image inventory

| Agency | Count | Mission / imagery |
|---|---:|---|
| NASA | 50 | Apollo 11, 12, 14, 15, 16 and 17: surface rocks, soil, rovers, craters and orbital views |
| ISRO | 20 | Chandrayaan-3 rover/lander camera images and Chandrayaan-2 orbital science figures |
| ESA | 5 | SMART-1 lunar crater and polar terrain images |
| JAXA | 5 | SLIM navigation camera and processed multi-band camera surface images |
| Total | 80 | 42 surface photos, 27 orbital images, 9 processed surface images, 2 science figures |

The actual source pixels are downloaded from agency sites and resized to
at most 1100 pixels on the longest side where needed, converted to JPEG.
They are NOT AI-generated photos. Some are mosaics, annotated images,
false-color or stereo-anaglyph products from the agency, not raw RGB.
Original links are retained to obtain higher resolution files where available.

## How to use these datasets in your rover project
1. **Depth Terrain Hazard MLP:** train on the eight numerical synthetic
   features from the CSV/NPZ, or reconstruct features from original depth
   arrays. Real photo images do not provide metric depth, and cannot be
   substituted directly for these arrays. The photo collection can inform
   visual domain shift and scene taxonomy.
2. **Mission Site Ranker:** use the synthetic numerical site features.
   Real orbital imagery can provide useful geographic context; image pixels
   alone do not establish science value, terrain risk, thermal or battery
   margins. Need calibrated geospatial layers and site labels for real training.
3. **System Health MLP:** use synthetic six-feature data. Real training requires
   synchronized rover telemetry and reviewed operational-state labels.
4. **Computer vision (YOLO etc.):** use actual mission surface photos for visual
   annotation and exploratory experiments. Keep orbital images and annotated
   research figures separate from rover-camera data. Manifest tags are weak
   image-level descriptors prepared from inspection, not bounding boxes,
   masks, terrain driveability labels, or official ground truth. Create reviewed
   boxes/masks before training a detector. Do not treat images or appearance
   as evidence of water or ice. The real set is deliberately unassigned
   to training/validation/test. Split by mission, location or source observation,
   not random image rows; multiple views of a scene may be near duplicates.

## Source archives for further data collection

- NASA Image and Video Library: https://images.nasa.gov/
- NASA Apollo Image Atlas: https://data.nasa.gov/dataset/apollo-image-atlas-ae18c
- NASA Planetary Data System: https://pds.nasa.gov/
- ISRO Chandrayaan-3 gallery: https://www.isro.gov.in/chandrayaan3_gallery.html
- ISRO science data release: https://www.isro.gov.in/ISRO_EN/Release_of_Chandrayaan-3_science_data_to_the_Scientific_Community.html
- JAXA SLIM mission archive: https://darts.isas.jaxa.jp/en/missions/slim
- ESA Planetary Science Archive: https://www.cosmos.esa.int/web/psa

These additional archive URLs are for future calibrated data collection, not
additional data included in this ZIP.

## Rights and attribution
Retain each image's credit and source metadata. This is supplied as a
non-commercial educational and research collection. NASA imagery is generally
publicly usable for education, subject to NASA's media guidelines and third-party
rights. ISRO allows reproduction under its copyright policy with prominent
acknowledgement and exceptions for third-party materials. ESA items carry
the stated CC BY-SA 3.0 IGO / ESA Standard Licence and credits in the manifest.
JAXA material is subject to its site policy and credited co-owner rights;
check individual conditions before public redistribution. No agency endorses
this project. Do not assume unrestricted commercial or machine-learning
redistribution rights for third-party credited assets. Source policies:
- https://www.nasa.gov/nasa-brand-center/images-and-media/
- https://www.isro.gov.in/Copyright_Policy.html
- https://www.esa.int/terms-and-conditions/terms-and-conditions-for-images-and-videos
- https://global.jaxa.jp/policy.html

No real metric depth labels, raw synchronized rover telemetry, validated
navigation labels, or sample chemistry measurements are included.
