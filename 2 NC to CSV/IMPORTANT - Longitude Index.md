# Important Note on Longitude Indexing

## 1. Original Longitude Indexing Error

The original `Solar_Cf_nc_to_csv.py` and `Wind_Cf_nc_to_csv.py` scripts used to extract the ERA5 capacity factor data incorrectly interpreted the longitude indexing of the NetCDF files.

Specifically, the scripts assumed that:

- Index 0 corresponded to −180° (180°W).
- Index 720 corresponded to 0° (the Prime Meridian).
- Index 1439 corresponded to +179.75° (179.75°E).

In reality, the longitude dimension of the NetCDF files was ordered such that:

- Index 0 corresponded to 0° (the Prime Meridian).
- Index 720 corresponded to 180°.
- Index 1439 corresponded to 359.75°, equivalent to −0.25° (0.25°W).

As a result, the extracted capacity factor CSV files were assigned incorrect longitude labels. For example, the file named `scf_lat+30_lon-155.csv` actually contained data for 30°N, 25°E, rather than 30°N, 155°W.

Consequently, the downstream PyPSA results inherited these incorrect longitude labels. A PyPSA output file identified as representing the location (30°N, 155°W) therefore actually represented the location (30°N, 25°E).

The original indexing error resulted in a uniform 180° displacement in longitude. Latitude indexing was unaffected.

## 2. Correction During Post-Processing

This issue could be corrected during post-processing without repeating the global PyPSA optimizations.

All simulations used to generate the global results employed identical, constant hourly electricity demand profiles and geographically invariant technology cost parameters within each cost scenario. Additionally, both the wind and solar capacity factor datasets were extracted using the same incorrect longitude indexing.

Therefore, the wind and solar resource data remained geographically and temporally consistent with one another within each simulation. The indexing error affected only the longitude labels assigned to the simulations, not the numerical optimization results for the locations actually represented by the resource data.

After the PyPSA simulations were completed, the outputs were aggregated into CSV files containing the optimized system costs and other results for each latitude-longitude location, with rows representing longitude and columns representing latitude.

Before these aggregated results were used for plotting and analysis, the data rows were circularly shifted by 180 positions, equivalent to a 180° longitude shift on the 1° grid. This operation reassigned each simulation result to the correct geographic location without modifying its numerical value.

The correction is readily verified visually. Without the shift, spatial patterns in the results are displaced by 180° longitude, causing continental outlines to appear in incorrect locations. Applying the shift correctly aligns these patterns with geographic coastlines.

The plotting scripts subsequently used the longitude-corrected aggregated CSV files directly and required no additional longitude correction.

## 3. Validation of the Correction

Rerunning every global PyPSA optimization using correctly indexed capacity factor files would have required substantial computational resources while yielding equivalent numerical results.

Instead, the validity of the post-processing correction was verified using two independent approaches:

1. **Validation of capacity factor extraction.** The wind and solar capacity factor CSV files were regenerated using corrected extraction scripts that properly interpret the longitude indexing of the NetCDF files. Global plots of average wind and solar capacity factors generated from these correctly indexed files aligned with geographic coastlines without requiring any longitude shift.

2. **Validation of PyPSA optimization results.** Representative PyPSA optimizations were repeated using the correctly indexed capacity factor files. The resulting optimization outputs were compared with the corresponding geographically corrected results from the original simulations. These comparisons confirmed agreement between the two approaches.

These validation procedures confirmed that the one-time longitude correction applied during post-processing correctly reassigned the original optimization results to their intended geographic locations.

## 4. Relevant Code

Both the original and corrected capacity factor extraction scripts are included in this folder.

### Original extraction scripts

- `Solar_Cf_nc_to_csv.py`
- `Wind_Cf_nc_to_csv.py`

These scripts reproduce the original extraction workflow but assign longitude labels that are displaced by 180°.

### Corrected extraction scripts

- `solar_cf_nc_to_csv_correct_indexing.py`
- `wind_cf_nc_to_csv_correct_indexing.py`

These scripts correctly interpret the longitude indexing of the NetCDF files and generate geographically correct capacity factor CSV files directly.

The code used to apply the 180° longitude correction to the aggregated optimization results is provided in Folder 5.

## 5. Important Instructions for Reproducing the Results

**The longitude correction must be applied exactly once when using the original extraction scripts and must not be applied when using the corrected extraction scripts.**

Two workflows are therefore possible:

### Original workflow

1. Extract capacity factors using the original extraction scripts.
2. Perform the PyPSA optimizations.
3. Aggregate the optimization results.
4. Apply the 180° longitude correction during post-processing.
5. Perform plotting and analysis.

### Corrected workflow (recommended)

1. Extract capacity factors using the corrected extraction scripts.
2. Perform the PyPSA optimizations.
3. Aggregate the optimization results without applying the longitude correction.
4. Perform plotting and analysis.

Both workflows are mathematically equivalent under the geographically invariant demand and technology cost assumptions used for the global analysis.

The corrected workflow is recommended for future applications, particularly those incorporating geographically varying demand profiles, technology costs, or other location-specific model parameters.
