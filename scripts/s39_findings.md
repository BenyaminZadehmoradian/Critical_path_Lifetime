# S39 findings (2026-12-24, claude-opus-5-6)

Questions (plan items V7, V10, V12, V13): what do a real program, an idle state, correctly named RAM pin nets and simulated glitches
do to the margin? Fresh paths as in S35 (up to 2000 per implementation); only the activity changes.

1. Real program (V12). picorv32 with Dhrystone against the random firmware, seven implementations per part:
   28 nm median 4.25 against 4.22 %, single implementations -0.01 to +0.20 pp; 16 nm 1.66 against 1.88 %, -0.46 to +0.28 pp.
   At 28 nm the random firmware stands in well for a real program. At 16 nm the workload matters, because D differs by a factor of
   up to about three between quasi-static and toggling nets.
2. Two further designs (V13). serv random / idle / bound: 28 nm 3.66 / 3.78 / 4.31 %, 16 nm 1.67 / 2.71 / 2.84 %.
   xgmii_tx: 28 nm 3.14 / 3.85 / 4.44 %, 16 nm 1.72 / 2.37 / 2.65 %. Same picture as the six designs of the paper.
3. Net names (V7). With the net segments of Vivado all path nets of picorv32 have simulated activity. One of 14 margins changes:
   tightb at 16 nm, 2.32 -> 2.03 %. The other values of S29 / S35 hold.
4. Glitches (V10). Five usable timing simulations and one with a single timing message (blake2s, 16 nm). Glitches multiply the transitions
   by 4 to 33. They lower the margin by 0.04 to 0.51 pp at 28 nm and change it by at most 0.003 pp at 16 nm. With the 28 nm frequency
   factor held at its value up to 50 MHz the change is at most 0.003 pp: glitches hardly change the duty and act only through that
   factor. It was measured at 1.5 V with square waves. Functional simulation, used for all margins, is the conservative choice.
5. HCI. Largest toggle rate on a net of the listed paths, glitches included: 4,062 Mt/s (xgmii_tx, 28 nm). Coutet's HCI trend model gives
   at most 0.78 % of the BTI drift there. This replaces the 175 Mt/s and 0.15 % of C11, whose simulations had stimulus errors.
6. Three simulations without timing messages did not run: sha256 on both parts and sha512 on 16 nm. About 99 % of the nets that
   toggle in the functional simulation do not toggle. "No message" is therefore not enough; the script checks that the design runs.

Limits: one program on one processor. The cause of the three dead simulations is not known and needs a new Vivado run. HCI model: fitted
below 60 degC and 1.1-1.5 V, "trend" according to its author.
