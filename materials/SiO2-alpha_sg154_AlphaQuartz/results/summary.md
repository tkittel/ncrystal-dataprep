Alpha-quartz, stable up to 847 K. The structure is the X-ray powder
refinement of Antao et al. (2008), the phonon spectra are the VASP, Phonopy
and OCLIMAX calculation of K. Ramic (ESS), and the shapes of the uij come
from phonondb (PBEsol). The heat capacity is within 6% of NBS Monograph 21
from 20 to 300 K, the entropy at 298.15 K 1.5% below CODATA, and the msd at
298 K 8% (Si) and 5% (O) below the X-ray values of Kihara (1990). Below 15 K
the heat capacity is too high.

The spectra of phonondb and the Materials Project have too many low energy
phonons (the lowest branch of phonondb is 28% low at A, the Materials
Project has an unstable acoustic branch): their heat capacities are 29% and
19% above the data at 20 K, their entropies 5.5% and 4.3% high. NCrystal
treats inelastic scattering as incoherent, which is poor for single
crystals of quartz: below 0.3 eV their measured cross sections differ from
the curves by -6% to +20%.
