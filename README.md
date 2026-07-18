# India Locations Dataset

A ready-to-use dataset containing India's administrative hierarchy with geographic coordinates.

The repository includes:

- States and Union Territories
- Districts
- Sub-districts (Tehsils/Taluks)
- Latitude & Longitude for each administrative unit
- Bounding boxes (where available)

The included scripts can also be used to generate **blocks** for each district.

The data is provided in JSON format and can be used directly.

## Dataset Files

### `india_locations.json`

Contains the administrative hierarchy:

```
State
└── District
    └── Sub-district
```

### `india_locations_with_coords.json`

Extends the hierarchy with geocoded information:

- Latitude
- Longitude
- Bounding box (where available)
- Geocoding source (Photon)

### `india_locations_with_coords_small.json`

This file was the end goal for me. It differs from `india_locations_with_coords.json` in the following ways:
- Truncates (not rounds) coordinates to two decimal places. Example: `12.3499999 → 12.34` (not `12.35`)
- Removes bounding box information
- Uses shorter JSON keys
- Removes unnecessary whitespace while remaining machine-readable

This reduces the dataset size from **3505 KB** to **332 KB** (roughly **10% of the original size**) at the cost of reduced coordinate precision and the removal of bounding box information.

## Generate the Dataset Yourself

The repository also includes the scripts used to generate the dataset.

## Data Sources

- iGOD (India Portal) (administrative divisions)
- OpenStreetMap (Photon / Nominatim) (geographic coordinates)

## Notes

- Feel free to regenerate the dataset or modify the scripts for your own use.
- If you face any problems, please open an issue, and wait for me, or somebody else, to help you.
- If you want to contribute, please open an issue describing what you want to contribute, and directly submit a PR for the same.