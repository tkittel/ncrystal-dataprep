# Polycarbonate_C16O3H14: the msd of Saviot et al. 2000 against the file

Data: `saviot2000_fig1.csv`, <u^2> of bisphenol A polycarbonate glass from
15 to 390 K (IN6, elastic intensity, H), Fig. 1 of L. Saviot, E. Duval,
J. F. Jal and A. J. Dianoux, Eur. Phys. J. B 17 (2000) 661,
https://doi.org/10.1007/s100510070105, digitised by a script (figure only).

Convention (p. 4 of the arXiv version): 2W(Q) = Q^2 <u^2>/3, fitted to
ln S(Q,0,T)/S(Q,0,0) against Q^2. So the plotted <u^2> is three
dimensional, and it is the rise above the lowest temperature (15 K),
without the zero-point part. Compared: a third of it against the rise of
the msd of H (along a direction) of Polycarbonate_C16O3H14.ncmat of
NCrystal 4.4.6 above its value at 15 K (0.0241 Aa^2), from its VDOS of H
(NCrystal analyseVDOS). The elastic window (80 micro-eV) also takes in
the anharmonic and relaxational motion which the paper finds from
slightly above 50 K, so above 50 K the measured
rise is an upper bound for a harmonic model.

| T [K] | measured <u^2>/3 [Aa^2] | file, msd(T) - msd(15 K) | file / measured |
| --- | --- | --- | --- |
| 30 | 0.0031 | 0.0016 | 0.52 |
| 50 | 0.0076 | 0.0046 | 0.61 |
| 80 | 0.0155 | 0.0101 | 0.65 |
| 110 | 0.0245 | 0.0161 | 0.66 |
| 170 | 0.0458 | 0.0290 | 0.63 |
| 220 | 0.0678 | 0.0403 | 0.59 |
| 300 | 0.1127 | 0.0586 | 0.52 |
| 390 | 0.1820 | 0.0797 | 0.44 |

Above 50 K the shortfall of the file grows with temperature, as expected
from the relaxations in the measurement. At 30 and 50 K, where the paper
sees harmonic motion only, the file rises at 52 and 61% of the measured
rate. The rise at low temperature is set by the lowest phonon energies:
the H curve of the file (averages of CH3 and aromatic CH groups from DFT
of crystalline amino acids, Romanelli et al. 2021, E^2 below 3.6 meV)
has too little weight there for this glass (the boson peak of
polycarbonate is at 1.65 meV, p. 8). The paper gives no uncertainties.
The digitised values are read to 1e-5 Aa^2, far below the 0.009 and
0.023 Aa^2 (3D) measured at 30 and 50 K.
