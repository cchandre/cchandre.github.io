---
layout: page
permalink: /research/
title: research
description: Research themes, recent highlights, software, and collaborative programs.
nav: true
nav_order: 1
toc:
  sidebar: left
---

## Core Research Themes

### Hamiltonian Reductions in Plasma Physics

The dynamics of a non-collisional plasma is described by a kinetic evolution equation for the particle distribution function in phase space (Vlasov equation) coupled with evolution equations for the electromagnetic fields (Poisson, Ampère, or Maxwell equations).

My work focuses on first-principles modeling in connection with numerical codes being developed worldwide toward integrated simulations of magnetic fusion plasmas such as those encountered in tokamaks. This modeling relies on dynamical reductions for fluid and kinetic descriptions of magnetically confined fusion plasmas, aiming at a hierarchy of models corresponding to successive physical approximations. Applying Hamiltonian tools—Poisson algebras, Dirac constraints, and variational methods—reveals the stability properties of equilibria, the origin of conserved quantities (Casimir invariants and symmetries), and pathways to control strategies for improved plasma confinement.

*Keywords:* Hamiltonian systems, Poisson algebras, variational methods, dynamical reductions, kinetic equations.

### Multiple Ionizations of Atoms and Molecules Driven by Intense Laser Pulses

How and when are ionized electrons driven back to the ionic core by an ultrastrong, ultrashort laser pulse? Answering this question is central to High Harmonic Generation (HHG) and nonsequential multiple ionization. In the recollision scenario, after ionization an electron is hurled back to the parent ion by the laser field alone, transferring its kinetic energy to core electrons or emitting high-frequency radiation upon recombination.

A classical mechanical treatment offers two complementary advantages: power-law scaling with system size (compared to the exponential complexity of quantum mechanics) and the notion of trajectories, enabling phase-space analysis on natural spatial and temporal scales. Studying ensembles of trajectories and invariant manifolds reveals the underlying mechanisms and suggests ways to control strong-field processes.

*Keywords:* electron-electron interaction, high harmonic generation, ionization and recollision processes, invariant manifolds, N-body problem, billiards.

### Renormalization for Hamiltonian Flows

We investigated the stability of classical Hamiltonian systems with two and three degrees of freedom using renormalization-group methods. A key mechanism of the transition to chaos is the break-up of invariant tori, which governs long-term stability. By constructing a renormalization transformation as a canonical change of coordinates targeting dominant resonances, the set of Hamiltonians with smooth invariant tori forms a simple attractive set, while critical non-smooth tori lie on a fractal surface—the stable manifold of a strange set encompassing irrational frequencies—establishing universality of invariant-torus break-up.

*Main reference:* C. Chandre, H. R. Jauslin, *Physics Reports* **365**, 1 (2002).

*Keywords:* renormalization group, Hamiltonian systems, KAM theory, break-up of invariant tori.

### Control of Hamiltonian Chaos

Controlling chaotic transport is a central challenge in particle accelerators, free-electron lasers, and magnetically confined fusion plasmas. Rather than tilting individual trajectories—which is impractical for many-body systems—our strategy modifies the phase-space structures themselves by adding a small, apt perturbation or tuning system parameters, building transport barriers without significantly altering the original system.

*Main reference:* C. Chandre, G. Ciraolo, F. Doveil, R. Lima, A. Macor, M. Vittot, *Physical Review Letters* **94**, 074101 (2005).

*Keywords:* chaos control, KAM theory, electrostatic turbulence in plasmas.

### Time-Frequency Analysis of Chaotic Systems

We devised a method to analyze phase-space structures of Hamiltonian systems using a continuous wavelet time-frequency decomposition of trajectories. The ridges of the time-frequency landscape (instantaneous frequencies) detect resonance trappings and transitions and characterize weak versus strong chaos, with applications including the hydrogen atom in crossed magnetic and elliptically polarized microwave fields.

*Main reference:* C. Chandre, S. Wiggins, T. Uzer, *Physica D* **181**, 171 (2003).

*Keywords:* time-frequency analysis, wavelets, Hamiltonian systems, resonances.

---

## Research Highlights

### pyHamSys *(Nov 2025)*

**pyHamSys** (*Python Hamiltonian Systems*) is a Python library for scientific computing involving Hamiltonian systems. It provides tools to model, analyze, and simulate Hamiltonian systems, offering a streamlined environment for implementing and running symplectic-split integrators that preserve geometric structure over long integration times.

```bash
python3 -m pip install pyhamsys
```

- GitHub: [cchandre/pyhamsys](https://github.com/cchandre/pyhamsys) · PyPI: [pyhamsys](https://pypi.org/project/pyhamsys/)

### Tailored Molecular Tools to Observe Actin Filament Organization in Living Cells and Tissues *(Apr 2025)*

Using fluorescence polarization microscopy (polarimetry) with newly engineered, rotationally constrained fluorescent reporters combined with the open-source software **PyPOLAR**, an international collaboration led by Institut Fresnel revealed how actin filaments organize inside living cells and tissues.

- Reference: C. S. Martins et al., *Genetically encoded reporters of actin filament organization in living cells and tissues*, [Cell **188**, 2540 (2025)](https://doi.org/10.1016/j.cell.2025.03.003).
- Press highlight: [CNRS Actualités (INSIS)](https://www.insis.cnrs.fr/fr/cnrsinfo/comment-les-filaments-dactine-sorganisent-linterieur-des-cellules-et-des-tissus-vivants) · Fig. 5A Honorable Mention, [2026 Drosophila Image Award](https://drosophila-images.org/).

### What Is a Kramers-Henneberger Atom? *(Jan 2025)*

Kramers-Henneberger (KH) atoms are laser-dressed atomic states in which electrons undergo quiver motion while remaining weakly bound to the atomic core. We demonstrated that KH atoms are structured by asymmetric periodic orbits—visible in quantum simulations as quantum scars—rather than solely by the averaged KH potential.

- Reference: E. Floriani, J. Dubois, C. Chandre, *Scars of Kramers-Henneberger atoms*, [The European Physical Journal D **78**, 152 (2024)](https://doi.org/10.1140/epjd/s10053-024-00942-3).

### Four-Field Hamiltonian Fluid Closures of the 1D Vlasov-Poisson Equation *(Jul 2024)*

The accompanying Mathematica notebook for our Hamiltonian fluid closure work was featured in the Wolfram Community editorial columns:

- [Wolfram Community Post](https://community.wolfram.com/groups/-/m/t/3204625) · Featured in [Staff Picks](http://wolfr.am/StaffPicks) and [Publication Materials](http://wolfr.am/PubMat).
- Reference: C. Chandre, B. A. Shadwick, *Physics of Plasmas* **29**, 102101 (2022).

### PyPOLAR *(Feb 2023)*

**PyPOLAR** is a Python-based desktop application for analyzing polarization-resolved microscopy data to measure molecular orientation and order in biological samples (1PF, CARS, SRS, SHG, 2PF, and 4POLAR 3D fluorescence), available on Windows and macOS.

- GitHub: [cchandre/Polarimetry](https://github.com/cchandre/Polarimetry) · Website: [fresnel.fr/polarimetry](https://www.fresnel.fr/polarimetry)

### Timing the Release of Electrons by an Elliptically Polarized Laser Pulse *(Jun 2020)*

In elliptically polarized laser pulses, the pulse envelope acts as a clock governing electron release: returning electrons that carry structural information back to the ionic core are those that leave early and slowly—revisiting the fable of the tortoise and the hare.

- References: J. Dubois, C. Chandre, T. Uzer, [Physical Review Letters **124**, 253202 (2020)](https://doi.org/10.1103/PhysRevLett.124.253202); [Physical Review E **102**, 032218 (2020)](https://doi.org/10.1103/PhysRevE.102.032218).

### Capturing Photoelectron Motion with Guiding Centers *(Sep 2018)*

By mapping strong-field photoelectron motion onto guiding-center dynamics, we derived a reduced model that naturally incorporates Coulomb focusing and asymmetry, separating direct from rescattered ionization and explaining the bifurcation observed in experimental photoelectron momentum distributions.

- Reference: J. Dubois, S. A. Berman, C. Chandre, T. Uzer, [Physical Review Letters **121**, 113202 (2018)](https://doi.org/10.1103/PhysRevLett.121.113202) · Featured in *Physics Buzz*.

### Coherent Buildup of High-Order Harmonic Radiation *(Jun 2018)*

We presented a classical self-consistent model for high-order harmonic generation during intense laser pulse propagation through an atomic gas, achieving quantitative agreement with quantum models for blueshift and intensity reduction while uncovering a propagation-driven cutoff extension via phase-space analysis.

- Reference: S. A. Berman, J. Dubois, C. Chandre, M. Perin, T. Uzer, [Physical Review A **97**, 061402(R) (2018)](https://doi.org/10.1103/PhysRevA.97.061402).

### Single and Double Ionization of Magnesium by Electron Impact *(Feb 2017)*

Using a classical Hamiltonian model for electron impact on magnesium with two active outer-shell electrons, we identified the chaotic pathways governing single and double ionization and showed that the sequential Two-Step 2 mechanism dominates over Two-Step 1.

- Reference: J. Dubois, S. A. Berman, C. Chandre, T. Uzer, [Physical Review A **95**, 022713 (2017)](https://doi.org/10.1103/PhysRevA.95.022713) · Featured in *Physical Review A* Kaleidoscope.

### Hamiltonian Reductions of the 1D Vlasov Equation & Incomplete Dirac Reduction *(2015–2016)*

We studied Hamiltonian fluid closures of the 1D Vlasov equation via phase-space moments—showing how the Jacobi identity generates Casimir invariants—and developed incomplete Dirac reduction for constrained Hamiltonian systems with first-class constraints using the Moore-Penrose pseudoinverse.

- References: C. Chandre, M. Perin, [Journal of Mathematical Physics **57**, 032902 (2016)](https://doi.org/10.1063/1.4944720); C. Chandre, [Annals of Physics **361**, 1 (2015)](https://doi.org/10.1016/j.aop.2015.06.011).

### Recollision Scenario Without Tunneling *(Mar 2014)*

We resolved a long-standing paradox in strong-field ionization by showing that the tunneling step is not required to interpret high-harmonic cutoffs: recolliding periodic orbits and their stable/unstable manifolds organize recollision dynamics while fully retaining the ionic Coulomb potential.

- Reference: A. Kamor, C. Chandre, T. Uzer, F. Mauger, [Physical Review Letters **112**, 133003 (2014)](https://doi.org/10.1103/PhysRevLett.112.133003).

---

## Programs & Networks

### MSRI Semester on Hamiltonian Systems *(Aug–Dec 2018)*

Research Professor at the Mathematical Sciences Research Institute (MSRI, now SLMath), Berkeley, CA, for the semester program [*Hamiltonian Systems, from Topology to Applications through Analysis*](https://www.msri.org/programs/305).

### TraX — Stability and Transitions in Physical Processes *(2017–2021)*

Horizon 2020 Marie Skłodowska-Curie RISE network investigating dynamical structures governing transitions in celestial mechanics, chemical physics, and atomic physics ([traxnetwork.eu](https://www.traxnetwork.eu/)).
