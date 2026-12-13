# Style of the data files

The data files of the standard library keep the style of their headers so
far: comments which say what the material is and where every part of the
data comes from, short enough to be read. The format itself is described
in `docs/ncmat_doc.md` of NCrystal. Files are written for the NCMAT version
of the NCrystal in `ncrystal/ncrystal.toml` (v8 for NCrystal 5.0.0).

## Header

```
NCMAT v8
#
# Aluminium (Al, fcc, cubic, SG-225 / Fm-3m)
#
# Under usual conditions this phase exists from 0 to 933K.
#
# Structure converted from:
#
#    "Second edition. Interscience Publishers,
#     New York, Cubic closest packed, ccp, structure"
#    Wyckoff R W G (1963)
#    Crystallography Open Database entry 9008460
#    https://www.crystallography.net/cod/9008460.html
#
# This crystal structure is also compatible with structure obtained from:
#
#    https://www.crystallography.net/cod/9012428.html
#    https://www.materialsproject.org/materials/mp-134
#
# The VDOS curve was ...
#
```

- First the name, with formula, common names, crystal system, and space
  group number and symbol, then (if known) the conditions where the phase
  exists. The website of ncrystal-datalib shows this first line as the
  title of the material, so it must be correct and consistent across all
  files.
- `Structure converted from:` followed by the reference: title in quotes,
  authors, journal and year, `DOI: https://dx.doi.org/...`, the database
  entry and its address. Always the address, as tools read them (e.g.
  `produce_validation_plot`). Add `[with H->D]` (or other replacements)
  after an address whose structure has other elements, e.g. a hydride for
  a deuteride.
- `This crystal structure is also compatible with structure obtained
  from:` lists addresses of other entries (COD, Materials Project) which
  agree with the structure. Keep these: they are used for automatic
  checks. Only list entries which were checked.
- Then where the dynamics come from (VDOS: publication and figure or
  calculation, and how it was obtained), with a full reference.
- Then short notes, where they apply:
  - fixes made to input data (e.g. "Biso values given as Uiso in the CIF
    file were converted.");
  - `uij` deliberately omitted for nearly isotropic sites;
  - where the `uij` come from (CIF or phonons), and that only their shape
    is used;
  - anything a user needs to know to use the file well.
- Describe the file as it is, never its history ("the earlier version of
  this file ..."): to explain why an obvious source is not used, state what
  that source has. History goes in the CHANGELOG entry.
- Addresses with `https://`. Check they work.
- Check author lists of cited papers (e.g. at Crossref). Many old files
  give the OCLIMAX paper (doi 10.1021/acs.jctc.0c00569) a third author,
  Kolesnikov: it has only Cheng and Ramirez-Cuesta.
- Lines of at most 80 characters.
- No embedded `NCRYSTALMATCFG[dcutoff=...]`: NCrystal chooses dcutoff
  itself (such lines are being removed from the stdlib).

## Data

- `@ATOMSITES` rather than `@ATOMPOSITIONS`, and the representative site
  positions of the CIF file (the `uij` belong to them).
- Numbers with as many digits as the source has, not more.
- VDOS curves as produced by `NCMATComposer`, after checking that the
  curves are not changed in a way that matters (msd, mean energy).
