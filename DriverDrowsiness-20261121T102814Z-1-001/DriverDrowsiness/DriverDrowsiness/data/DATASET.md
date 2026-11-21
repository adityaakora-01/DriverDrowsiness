# Dataset inspection

**Source.** The user supplied `dataset.zip`. The archive is included byte-for-byte in this directory. SHA-256 is `565aa40491dc910d2a748f4ee9de5526e7046d3404d35d57b76d02e452e54e87`. There is no source URL, publisher, subject ID or license in the archive. No external dataset was used. Its two distinct input types match the two classification tasks.

| Original directory | Content | Total | Train | Validation | Test |
| --- | --- | ---: | ---: | ---: | ---: |
| train/Open | Single open eye | 726 | 504 | 112 | 110 |
| train/Closed | Single closed eye | 726 | 504 | 112 | 110 |
| train/no_yawn | Driver scene, no yawn label | 725 | 507 | 109 | 109 |
| train/yawn | Driver scene, yawn label | 723 | 506 | 108 | 109 |
| **Total** | | **2,900** | **2,021** | **441** | **438** |

**Integrity and quality.** All 2,900 files decoded. The image headers identify 2,896 JPEGs and four PNGs with a .jpg extension. There were zero byte-identical or decoded-pixel duplicates and zero conflicting exact labels. The archive comprises still images. All driver photographs are 640 × 480. Eye widths range from 50 to 1,625 pixels and eye heights from 40 to 1,625. A systematic visual review of every ninth image in each numerically sorted folder confirmed the eye/scene distinction and sampled label meanings. Visible variation includes eyeglasses, sunglasses, hard shadows, viewing direction and partial lid closure. Mouth labels describe the scene as supplied. The photographs provide no duration labels or measured fatigue ground truth.

**Cleaning and split.** The original folder named `train` is the whole upload. The preparation script creates a new group-aware split. It joins exact matches, near matches including horizontal reflections, corresponding eye IDs and blocks of eight neighboring eye IDs across labels. For full driver images it also links visually similar vehicle backgrounds/clothing and consecutive near-neighbor shots, including matches across the two mouth labels. Fourteen eye pairs and 5,703 full-scene pairs met the perceptual/normalized-thumbnail similarity rule. These are similarity links and can overlap. Transitive group membership keeps connected samples in a single split. A fixed-seed group shuffle selects a near 70/15/15 class balance. No known group crosses splits. Repeated individuals with different appearance can escape these proxies. Subject-independent accuracy remains unverified.

**Processed copy.** `processed/manifest.csv` records the original path, decoded format, byte/pixel hashes, dimensions, quality measurements, group, split and feature availability. `processed/features.npz` provides normalized eye images and mouth ratios aligned to manifest row IDs. Training images alone are augmented. Three test and sixteen training full-scene images lacked a single trackable face; they remain in the manifest. The validation set had complete face-feature coverage. See `processed/audit.json` for per-class counts and brightness percentiles.
