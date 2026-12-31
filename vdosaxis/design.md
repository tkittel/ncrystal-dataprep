# Per-axis VDOS curves in NCMAT files: state of the design

State on 2026-12-31. Nothing is implemented. The feature is planned for NCMAT
v8, which comes with NCrystal 5.0.0. Code names refer to the development
version of NCrystal 4.4.7. How the curves of each axis are obtained from
phonons is described in [process.md](../docs/process.md).

Each point is marked with its status:

- **Agreed**: decided or approved by the maintainer.
- **Proposed**: suggested, but not approved by the maintainer.
- **Open**: undecided, with the alternatives.

## 1. Goal

The `uij` of an `@ATOMSITES` line gives the shape of the thermal ellipsoid of
a site. The `@DYNINFO` section gives only one VDOS per label, averaged over
all directions. For inelastic scattering NCrystal therefore splits that
average among the axes of the ellipsoid by a guess: softer axes get more of
the low-energy modes. Phonon calculations give the actual spectrum of each
axis. The goal is to let files carry these curves, and to use them instead of
the guess.

## 2. NCMAT syntax

Hard constraints:

- `@ATOMSITES` and `uij` keep their syntax, and cif2ncmat output does not
  change.
- No repeated keys within a section.
- Files without the added fields behave as before.

Proposed fields in `@DYNINFO` sections of type `vdos`, instead of
`vdos_density`:

| Field                 | Axis of the uij ellipsoid |
|-----------------------|---------------------------|
| `vdos_density_major`  | largest uij eigenvalue    |
| `vdos_density_middle` | middle uij eigenvalue     |
| `vdos_density_minor`  | smallest uij eigenvalue   |

- All curves share `vdos_egrid` and follow the rules of `vdos_density`. Each
  is normalised on its own.
- Three equal eigenvalues: plain `vdos_density`. Two equal (uniaxial):
  `major` and `minor`, and the one of the repeated eigenvalue counts twice in
  the average. All different: all three fields.
- `vdos_density` can not be combined with these fields.
- Every site of the label must have a `uij`, all with the same number of
  distinct eigenvalues.

Example (MgD2, curves shortened):

    @ATOMSITES
      D .194 .806 1/2 uij 0.02476 0.02476 0.0165 0.01072 0 0
      Mg 0 0 0 uij 0.01158 0.01158 0.00741 -0.00154 0 0
    @DYNINFO
      element  D
      fraction 2/3
      type     vdos
      vdos_egrid           0.001 0.1305
      vdos_density_major   .0001811 .0004541 .0007192 .00084 .001577 ... 0
      vdos_density_middle  .0001351 .000199 .0004789 .0005641 .0008727 ... 0
      vdos_density_minor   .0001466 .0003675 .000589 .0006846 .001321 ... 0

## 3. Physics

**Agreed: the curves define the vibration amplitudes, the uij only the axis
directions.**

- The mean squared displacement (msd) along each axis at the temperature of
  the material comes from the curve of that axis.
- When a file is loaded, the axis directions of the uij of each site are kept
  and its eigenvalues are replaced by the msd values of the curves.
- Elastic scattering (Bragg and incoherent elastic) uses the rebuilt uij, and
  inelastic scattering uses the curves. Both then assume the same vibrations
  at every temperature.
- The rebuilt uij is never more anisotropic than the spectrum allows.

Why not the alternatives:

- **Curves for inelastic scattering only:** the ratios of the msd values change
  with temperature but those of the uij do not, so elastic and inelastic
  scattering would disagree even for perfect data.
- **uij ratios valid at a stated temperature, curves give the change from
  there:** keeps measured uij ratios. It needs a reference temperature in the
  file, and the disagreement with inelastic scattering stays.
- **Absolute uij values, with the difference to the curves taken as static
  disorder:** changes the meaning of uij, and a negative difference has no
  physical meaning.
- **Finding the temperature which fits the uij best:** ratios hardly depend on
  temperature, and often nothing fits. Useful as a check at most.

The choice does not block the alternatives. If a later NCMAT version uses one
of the two in the middle, v8 files are converted when loaded: use the msd of
the curves at any reference temperature as uij eigenvalues (or zero static
disorder).

What the load step needs: eigenvectors (`calcUcartEigenvalues` in
`NCUijUtils` gives only eigenvalues), the conversion back to the uij
convention, and a check of the site symmetry afterwards.

## 4. Labels

- Sites which vibrate differently need different curves, hence different
  labels. Sites whose ellipsoids only point in different directions can share
  one label.
- Different uij eigenvalues within one label are lost, since all sites use the
  msd of the shared curves. This can be legitimate data: in graphite the
  carbon atoms at (0,0,1/4) and (1/3,2/3,1/4) are not related by symmetry.
- **Proposed:** a warning which suggests separate labels, if the uij shapes of
  the sites of a label with curves disagree by more than some tolerance.

## 5. Interfaces

**Agreed:**

- ABI changes are possible for NCrystal 5.0.0. The maintainer is asked before
  each change of a public header.
- User code must not break without need. It must fail with a clear error,
  saying what to do instead, if it would silently do something wrong. A
  warning is enough where the result is merely less good.
- `vdosOrigEgrid()` and `vdosOrigDensity()` never return an average with just a
  warning, since they promise the curve given in the file.
- Plots show the curves of the axes and their average.
- All NCrystal code and the notebooks get full support. Nothing is skipped for
  convenience.
- The maintainer wants to remove the cross section from `VDOSData`. It is a
  trivial scaling which spoils caching.

**Proposed:**

- `vdosOrigEgrid()` and `vdosOrigDensity()` raise an error for entries with
  axis curves. A cheap check (e.g. `hasAxisCurves()`) avoids having to catch
  it. The Python functions raise their own error with Python names. The error
  refers to a documentation section with these replacements:

  | Purpose                         | Use instead                             |
  |---------------------------------|-----------------------------------------|
  | copy to another material        | `NCMATComposer.set_dyninfo_from_object` or `transfer_dyninfo_objects` |
  | plot                            | `plot_vdos`                             |
  | msd, effective temperature      | `analyseVDOS()`                         |
  | scattering kernel               | `loadKernel()` or `extract_custom_knl()` |
  | regrid, compare with other data | the accessor of the axis curves         |

- `analyseVDOS` also returns values per axis (the maintainer: "could").

What the averaged spectrum is good for: the averaged msd, the effective
temperature, normalisation and sum rules. A kernel made from it is only the
isotropic approximation.

## 6. Open questions

A and B shape the code most.

**A. Where the curves live in the API.**

1. An accessor on `DI_VDOS`. Existing code keeps running with the averaged
   spectrum. The maintainer has doubts about extending this class, since such
   code may use the average where it should not.
2. A separate dynamic info type, like `DI_VDOSDebye`. Nothing uses the average
   by accident. But code which selects entries by type silently skips such
   atoms, and code with an "unsupported type" branch fails with a message
   NCrystal does not control.
3. In the spectrum object `VDOSData`, as optional curves. What
   `DI_VDOS::vdosData()` returns is then complete, and every function taking a
   spectrum gets the curves. Code reading the density values itself still sees
   only the average. This is the recommended choice.

With 1 and 2, the cache wrapper `DI_VDOSShPtr` needs care, so that the curves
are not lost.

**B. What `VDOSData` contains.** In C++ it has temperature, atom mass and
cross section. The Python class `AnyVDOS` has neither temperature nor mass.

- Keep temperature and mass: fewer changed function signatures.
- Spectrum only: matches Python and caches better, since the spectrum depends
  on neither. All C++ functions expanding a spectrum then need them as
  arguments.

**C. Python name.** Rename `AnyVDOS` to `VDOSData`, with `AnyVDOS` as alias, so
that the C++ and Python names match (idea of the maintainer). Needs B first.
Plain arrays should still be accepted and mean an isotropic spectrum.

**D. Python functions taking a spectrum.**

- `NCrystal.vdos.extractKnl(di,...)` uses only the average, also for atoms with
  just a uij, while `di.extract_custom_knl()` includes the anisotropy.
  Proposed: it uses the uij and the curves of the entry, and explicit
  `displacement_shapes` are then an error.
- `extractGn(di,...)`: proposed to return results per axis and for the average.

**E. Inelastic powder average.** NCrystal has two methods (`NCVDOSDirSpectra.hh`):
each site by itself, using spectra per axis, or all sites of an atom together
with one energy dependent factor, which is cheaper. Curves fit directly into
the first one. The question is whether the second one needs a version with
curves too.

Not yet discussed with the maintainer: all sites of a label with curves have the same three
spectra, and the powder average does not depend on the directions of the axes.
One average per label is then enough, however many sites it has. This removes
most of the reason for the cheaper method.

**F. Checks.** Proposed:

- Errors: wrong number of curves, and eigenvalues equal within 0.1% (the uij
  tolerance) without symmetry requiring it.
- Warnings: msd values of the curves ranked differently from the uij
  eigenvalues, and msd ratios far from the uij ratios.

The worry of the maintainer is false positives, e.g. two nearly equal axes, or
measured uij with calculated curves. Exchanging the curves of two axes does not
change powder averaged inelastic scattering, but with section 3 it does change
the rebuilt uij and thereby elastic scattering. The ranking check is therefore
important (not yet discussed with the maintainer).

**G. Energy grids.** Proposed: only the shared `vdos_egrid`, and separate grids
per curve only if real data needs them.

**H. Data files.** Whether files of the standard library, such as MgD2, get
curves per axis. This replaces their VDOS by one from another calculation.

**I. `PhononDOSAnalyser`.** Output per axis, if its input contains the
projections. Not checked.

## 7. Places in the code

| What | Where |
|---|---|
| Parsing and checks of the fields | `NCParseNCMAT.cc`, `NCNCMATData.cc` |
| Rebuilding the uij | `NCLoadNCMAT.cc`, `NCUijUtils` |
| `DI_VDOS`, `VDOSData`, cache | `NCInfoTypes.hh`, `NCSABData.hh`, `NCVDOSCache.hh`, `NCInfoBuilder.cc` |
| Kernels (all routes end in the same function) | `NCDynInfoUtils.cc`, `NCVDOSToScatKnl.cc`, `NCVDOSDirSpectra.hh` |
| Output | `NCDump.cc`, browse and VDOS queries |
| Python | `NCMATComposer`, `vdos2ncmat`, `plot_vdos`, `AnyVDOS`, `ncmat2endf` |
| Documentation | `ncmat_doc.md`, `docs/info`, changelog |

Without changes, `NCMATComposer.set_dyninfo_from_object`,
`transfer_dyninfo_objects` and `vdos2ncmat` would write the averaged curve to
files and silently lose the axis curves.

`nctool --dump` should print the axes of each site as [uvw] directions with
their curves. Tools writing curves should name the direction of each axis in a
comment.

Tests: the MgD2 example, three equal curves giving exactly the isotropic
result, curves changing the kernel, the same msd in elastic and inelastic
scattering at several temperatures, copies with the composer, and the output of
`vdos2ncmat`, `ncmat2endf`, dump and plots.

## 8. Evidence from MgD2

Calculated with phonopy from the force constants of phonondb mp-23710 (PBEsol,
A. Togo), with the mass of D, at 293 K. Mesh of 21x21x31 points, Gaussian
smearing of 0.08 THz.

| Site | Axis   | Rank   | msd [Aa^2] | Mean energy [meV] |
|------|--------|--------|------------|-------------------|
| D    | [110]  | major  | 0.0356     | 49.0              |
| D    | [001]  | middle | 0.0166     | 91.9              |
| D    | [1-10] | minor  | 0.0142     | 114.2             |
| Mg   | [1-10] | major  | 0.0133     | 24.8              |
| Mg   | [110]  | middle | 0.0102     | 29.5              |
| Mg   | [001]  | minor  | 0.0075     | 35.4              |

- The msd values calculated from the curves agree with those of phonopy.
- D along [110] holds nearly all modes at 40-65 meV, so the inelastic
  scattering changes noticeably.
- Nearly equal msd values do not mean similar curves: [001] and [1-10] of D
  differ by 15% in msd, but have mean energies of 92 and 114 meV.
- Six curves on a 0.5 meV grid take 4.4 KB, the two averaged curves of the
  standard library file 3.0 KB.
- That file has its VDOS from another calculation (PBE, Campi and
  Bernasconi), with D bands 2-4 meV lower.
- Among the eight data files with uij considered for this design, the smallest
  difference between eigenvalues not required to be equal by symmetry is 8.6%
  (O in anatase).

## 9. Dropped

- Axes given as [uvw] directions in `@DYNINFO`: hard to relate to the uij, and
  some sites need non-integer directions.
- Axes on the `@ATOMSITES` line instead of `uij`: breaks the constraints of
  section 2.
- Curves ordered by eigenvalue without names: less readable.
