# Data Guide

This folder contains four JSON exports: shark, ray, guitarfish, and user records. Each file is a JSON array, and each array element is one record. The species files share a general structure, but their measurement fields differ; a field present in one species file may not exist in another.

## Reading the files

For example, load the shark records in Python:

```python
import json
from pathlib import Path

records = json.loads(
    Path("sarob.sharks.json").read_text(encoding="utf-8")
)

for record in records:
    print(record["species"], record.get("total_length"))
```

Use the corresponding filename for other records:

- `sarob.sharks.json`
- `sarob.rays.json`
- `sarob.guitars.json`
- `sarob.users.json`

Use `.get("field")` when a field may be absent, and check for `null` values before using a value. In Python, JSON `null` becomes `None`.

## Species record fields

The shark, ray, and guitarfish files contain species observations. Fields common to these files include:

| Field | Meaning |
| --- | --- |
| `_id` | Record identifier, represented as a MongoDB Extended JSON object such as `{"$oid": "..."}`. |
| `species` | Recorded species name. |
| `life_stage` | Recorded life stage, such as juvenile or adult. |
| `gender` | Recorded sex code, commonly `M` or `F`. |
| `weight` | Recorded weight as a number.  |
| `dataCollector` | User ID associated with collecting the record. It can be compared with a user's `_id.$oid`; some IDs do not resolve to a user in the included user export. |
| `location` | Two-number coordinate array. The examples appear to store latitude followed by longitude; confirm the field convention before using coordinates in analysis. |
| `images` | Image metadata and S3 object names; see [Images and S3](#images-and-s3). |
| `additionalInfo` | Catch and sale context; see [Additional information](#additional-information). |
| `collectedAt` | Collection timestamp, wrapped in a MongoDB Extended JSON `$date` object. |
| `createdAt` | Record creation timestamp, wrapped in a MongoDB Extended JSON `$date` object. |
| `__v` | Mongoose version metadata; generally not a biological measurement. |

Measurement fields vary by species type:

| File | Measurement fields present in that file |
| --- | --- |
| `sarob.sharks.json` | `total_length`, `fork_length`, `dorsal_fin_length` |
| `sarob.rays.json` | `disk_length`, `disk_width`, `tail_length`, `pre_orbital_length` |
| `sarob.guitars.json` | `snout_length`, `head_length`, `proctoral_fin_to_fin_length`, `dorsal_fin_length`, `pre_orbital_length`, `total_length` |

These are numeric measurements, but the exports do not document their units. `proctoral_fin_to_fin_length` is the spelling used in the data; preserve that spelling when accessing it.

Sex- or reproductive-related fields may include:

| Field | Meaning |
| --- | --- |
| `clasper_length` | Recorded clasper length; may be `null`. |
| `clasper_isHard` | Recorded clasper hardness flag; may be `true`, `false`, or `null`. The capitalization is part of the field name. |
| `pregnant` | Recorded pregnancy flag; may be `true`, `false`, or `null`. |
| `number_of_pups` | Recorded pup count; may be an integer or `null`. |

`null` means no value is recorded; do not treat it as `false` or zero.

## Additional information

Species records may contain an `additionalInfo` object with:

| Field | Meaning |
| --- | --- |
| `gear_cought_with` | Fishing gear recorded for the catch. The spelling is as stored in the export. |
| `boat_type` | Recorded boat type. |
| `catch_location` | Named catch location. This is distinct from the coordinate array in `location`. |
| `bought_by` | Recorded buyer category or buyer. |
| `purpose` | Recorded purpose for the catch. |
| `price_per_kg` | Recorded price per kilogram. |
| `total_of_this_species` | Recorded count for this species in the catch. |
| `_id` | Identifier for the embedded additional-information object. |

## Images and S3

`images` is an object containing:

| Field | Meaning |
| --- | --- |
| `name` | Name associated with the image entry, commonly the contributor's name. |
| `dorsal_view` | Array of S3 object names for dorsal-view images. |
| `ventral_view` | Array of S3 object names for ventral-view images. |
| `lateral_view` | Array of S3 object names for lateral-view images. |
| `teeth_view` | Array of S3 object names for teeth-view images, or `null`. |
| `_id` | Identifier for the embedded image-metadata object. |

Each string in an image array is the exact object name (S3 key) in the bucket, not a local path or a complete URL. An empty array means no object names are listed for that view. Some entries may be `null` rather than an array, so handle both:

```python
images = record.get("images") or {}
for view in ("dorsal_view", "ventral_view", "lateral_view", "teeth_view"):
    for object_name in images.get(view) or []:
        print(view, object_name)
```

Use an object name as the S3 `Key` when retrieving the image. For example, with a configured `boto3` S3 client:

```python
s3.download_file(bucket_name, object_name, local_path)
```

The repository's `download.py` downloads objects from the configured bucket into `bucket-download/`; it does not generate public image URLs. See [README.md](./README.md) for its setup and configuration.

## User records and privacy

`sarob.users.json` is a separate array of user records. Its fields are:

| Field | Meaning |
| --- | --- |
| `_id` | User identifier, represented as `{"$oid": "..."}`. |
| `name` | User's name. |
| `role` | User role, for example `user` or `admin`. |
| `__v` | Mongoose version metadata. |

The user export contains personal contact information and credential values. Do not publish it, include its contents in logs, or expose it in examples. To look up a collector, compare `dataCollector` with each user's `_id.$oid`; handle IDs with no matching user record.

## Export-specific value formats

The exports use MongoDB Extended JSON wrappers for some values:

- Object IDs are objects with a `$oid` string, for example `_id["$oid"]`.
- Timestamps are objects with a `$date` string, for example `record["createdAt"]["$date"]`. The values are ISO-formatted timestamps and may end in `Z` to indicate UTC.

These wrappers are objects in the JSON file, not plain strings. When processing or converting the exports, account for that nesting.
