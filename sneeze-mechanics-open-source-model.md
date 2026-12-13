# An Open-Source Sneeze Mechanics Model: What the Existing Research Supports

## Executive Summary

An open-source sneeze mechanics model is feasible, timely, and scientifically defensible, provided it is scoped correctly. The literature does not support one universal model that predicts an individual sneeze. It supports a layered model with three separable parts: a reflex and trigger layer, an airflow and droplet-formation layer, and a cloud-transport and evaporation layer. Each layer has published parameters, open datasets, and open solvers. The strongest design is therefore not a single monolithic simulation. It is a modular, reproducible toolkit that couples a fast reduced-order puff model for everyday use with optional high-fidelity computational fluid dynamics for research, and that validates both against published particle image velocimetry, shadowgraph, and droplet-tracking benchmarks.

The central scientific risk is variability. No two sneezes are alike, and the same person does not sneeze identically twice. A credible model must therefore output distributions, ranges, and uncertainty, not a single deterministic sneeze. The central product risk is overclaiming health value. A sneeze mechanics model can support research, education, ventilation design, and hypothesis generation. It cannot diagnose infection, allergy, or disease from sneeze count alone.

## What a Sneeze Is Mechanically

A sneeze is a protective reflex that clears irritants from the nasal airway through a rapid, coordinated expulsion of air, mucus, and droplets. The reflex has an afferent sensory phase and an efferent motor phase. The sensory phase begins when chemical or mechanical irritants stimulate receptors in the nasal or nasopharyngeal mucosa, predominantly through primary afferent fibers of the trigeminal nerve [[1]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/). The motor phase is coordinated in the brainstem and produces inspiration followed by explosive expiration through the nose and mouth, together with eye closure, facial grimace, and glandular secretion.

Recent work has clarified key cellular components. MrgprC11-positive sensory neurons in the nasal cavity have been identified as sneeze neurons that specifically express neuromodulin B and respond to capsaicin, histamine, allergens, and influenza virus [[1]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/). These neurons activate neuromodulin B receptor-positive neurons in the brainstem sneeze-evoking region by releasing neuromodulin B [[1]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/). TRPV1 is also involved in transduction of chemical stimuli, and ablation of TRPV1 nasal sensory fibers in mice significantly reduced sneezing in response to capsaicin and histamine [[1]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/). The central integration involves the sneeze-evoking zone and the caudal ventral respiratory group in the medulla [[1]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/).

For modelling, this biology matters in two ways. First, triggers are heterogeneous: odorants, dust, pollen, smoke, allergens, infections, temperature change, light, and medication effects can all initiate the reflex [[1]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/). Second, the reflex is not a fixed motor program. Immune signalling, inflammation, and individual sensitivity modulate it [[1]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/). A mechanics model should therefore treat trigger and threshold as probabilistic inputs, not as deterministic causes.

## The Quantitative Core: Airflow

The most usable quantitative foundation comes from particle image velocimetry measurements of human sneezes.

| Parameter | Published value | Interpretation for a model |
| --- | --- | --- |
| Sneeze duration time | 430 ms ensemble average | Total exhalation window for the airflow model |
| Peak velocity time | First 20 ms | The sneeze is front-loaded; peak occurs almost immediately |
| Maximum airflow velocity | Approximately 15.9 m/s | Ensemble average; individual range 9.88 to 23.5 m/s |
| Temporal shape | Gamma distribution | The velocity-time curve can be parameterised, not assumed constant |
| Vertical spread angle | 15.1 degrees | Narrow vertical cone |
| Horizontal spread angle | 15.4 degrees | Narrow horizontal cone |
| Sample | 10 healthy young participants | Small, healthy, young sample; not representative of all populations |

These values come from high-frequency particle image velocimetry at 2,986 Hz on 10 healthy participants, with detailed temporal and spatial velocity distributions intended as boundary conditions and validation data for computational fluid dynamics [[2]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/). The study reports that the sneeze airflow lasts 430 ms, reaches peak velocity in the first 20 ms, and has a maximum velocity of approximately 15.9 m/s, with temporal variation following a gamma distribution [[2]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/). The vertical and horizontal spread angles are reported as 15.1 and 15.4 degrees respectively [[2]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/).

A second, older method gives a lower velocity and illustrates why method matters. Shadowgraph imaging of six volunteers who responded to a pepper stimulus found a maximum visible plume distance of 0.6 m and a derived maximum sneeze velocity of 4.5 m/s [[3]](https://journals.plos.org:443/plosone/article/file?id=10.1371/journal.pone.0059970&type=printable). The authors note that this is similar to cough velocities measured by the same method and far below older estimates of up to 100 m/s from Wells [[3]](https://journals.plos.org:443/plosone/article/file?id=10.1371/journal.pone.0059970&type=printable). The discrepancy is not an error in either study. Shadowgraph measures the visible plume boundary, while particle image velocimetry measures local air velocity. A model must therefore state which velocity it predicts: local air velocity at the mouth, droplet velocity, or visible plume-front velocity.

Droplet-tracking work adds a third velocity scale. Particle tracking velocimetry on 35 sneezes from four subjects found a mean droplet velocity of 2 to 5.4 m/s across subjects, with less than 10 percent of droplets travelling above 8 m/s and an average maximum droplet velocity of 16.5 m/s. The average droplet spread angle was 100 degrees. This distinction is crucial: air moves fast, droplets move slower on average, and a few droplets move very fast. A model that conflates air velocity with droplet velocity will overpredict range for most droplets and underpredict it for outliers.

## Droplet Size: The Most Consequential Uncertainty

Droplet size determines whether a particle falls quickly, evaporates into a long-lived nucleus, or remains suspended in the puff. The literature does not agree on a single distribution, and that disagreement is itself a finding the model must expose.

Han and colleagues measured sneeze droplets and found both unimodal and bimodal distributions. The geometric mean was 360.1 micrometres for the unimodal case and 74.4 micrometres for the bimodal case, with geometric standard deviations of 1.5 and 1.7 respectively [[4]](https://pubmed.ncbi.nlm.nih.gov/24026469/). For the bimodal case, the two peaks had geometric means of 386.2 micrometres and 72.0 micrometres [[4]](https://pubmed.ncbi.nlm.nih.gov/24026469/). The bimodal structure matters because large droplets and small droplets behave differently: large droplets fall ballistically, small droplets follow the puff.

A numerical cough-machine study using volume-of-fluid simulation with octree refinement found a droplet-size distribution close to a power law, N(d) proportional to d to the power of negative 3.32 for small sizes, and described the result as intermediate between log-normal and Pareto distributions [[5]](https://ar5iv.labs.arxiv.org/html/2101.05662). The same study modelled a thin liquid layer subject to a rapid 30 m/s air stream, with a liquid density of 1,000 kg/m3, air density of 1.2 kg/m3, and surface tension of 0.03 N/m [[5]](https://ar5iv.labs.arxiv.org/html/2101.05662). It found droplet formation through sheet puncturing, ligament formation, and pinch-off, with small droplets accelerating faster than large droplets because drag scales with diameter squared while mass scales with diameter cubed [[5]](https://ar5iv.labs.arxiv.org/html/2101.05662/).

The practical implication is that an open-source model should not hard-code one droplet distribution. It should offer at least three selectable distributions, log-normal, bimodal log-normal, and Pareto, with parameters drawn from Han, from the cough-machine work, and from user-supplied data, and it should show how the choice changes predicted range, fallout, and airborne fraction.

## Cloud Transport: The Puff, Not the Ballistic Droplet

The most important conceptual shift in the modern literature is from ballistic droplets to a multiphase turbulent buoyant cloud. Bourouiba and colleagues showed that coughs and sneezes are multiphase turbulent buoyant clouds with suspended droplets of various sizes, and developed a theoretical model of pathogen-bearing droplets interacting with a turbulent buoyant momentum puff [[6]](https://dspace.mit.edu/handle/1721.1/101386). The discrete fallout model predicts that droplets remain suspended until their settling speed matches that of the decelerating cloud, while a continuous fallout model adapts sedimentation from turbulent fluids [[6]](https://dspace.mit.edu/handle/1721.1/101386/). The study highlights that suspension of the smallest drops by circulation within the cloud extends the range of respiratory pathogens [[6]](https://dspace.mit.edu/handle/1721.1/101386/).

High-speed video at 1,000 frames per second shows a turbulent cloud of hot moist exhaled air, mucosalivary filaments and drops, and residues from droplet evaporation. The ejection lasts up to 150 ms and then transitions into a freely evolving turbulent puff cloud. This 150 ms ejection phase is shorter than the 430 ms airflow duration measured by particle image velocimetry, because the visible cloud and the measurable airflow are not the same quantity. A model must distinguish ejection, puff formation, and free puff evolution as separate phases.

High-fidelity large-eddy simulations reinforce the puff picture. One study simulated a cough or sneeze with an exhalation volume of 1 litre at an average velocity of 20 m/s, containing about 61,650 droplets ranging from 1 to 1,000 micrometres [[7]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/). It used a Pareto distribution, Ne(D) equals B divided by D squared, with B equal to 0.061 m, giving an ejected droplet volume of 13.2 microlitres [[7]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/). The simulations showed that larger droplets overshoot the puff and fall out quickly, while smaller droplets remain afloat and occupy the entire puff [[7]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/). The same study found that dry conditions increased the number of airborne potentially virus-laden nuclei by more than four times, because rapid evaporation reduced droplet fallout [[7]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/). That humidity effect is one of the most policy-relevant outputs a model can produce, and it is also one of the most sensitive to evaporation assumptions.

Pendar and Pascoa modelled sneeze and cough droplets with a fully coupled Eulerian-Lagrangian method in OpenFOAM, including droplet-air interaction, breakup, and turbulent dispersion [[8]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/). They found that droplet movement is mainly influenced by size, angle, velocity, and environmental factors, and that the safe distance should be increased to around 4 m during a sneeze [[8]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/). Wearing a face mask and bending the head during a sneeze reduced the contamination area to one-third and three-quarters respectively [[8]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/). These are useful validation targets, but they are model outputs, not universal constants. A new open model should reproduce them under stated assumptions and show how they change when assumptions change.

## What Already Exists in Open Source

The open-source landscape is fragmented. No single repository provides a complete, validated, end-to-end sneeze mechanics model. The pieces exist, but they are not yet assembled.

| Component | Open source status | What to reuse |
| --- | --- | --- |
| Airflow solver | OpenFOAM, GPL | Eulerian-Lagrangian droplet transport, LES, DPMFoam |
| Atomisation solver | Basilisk, free and open source | Volume-of-fluid, octree refinement, cough-machine setup |
| Reduced-order puff theory | Published equations, not a package | Bourouiba puff model, entrainment coefficient 0.24, drag parameter 0.22 |
| Sneeze simulation case | Holzmann OpenFOAM case, GPLv3 | DPMFoam sneezing case, Han bimodal distribution, gamma-like velocity profile |
| Audio detection | VocalSound, OPERA, SenseVoice | Sneeze detection, not mechanics |
| Sneeze frequency baseline | Published diary study, not a dataset | 80 people, 14 days, 95 percent below 4 sneezes plus nose blows per day |

OpenFOAM is produced by OpenCFD and is freely available and open source, licensed under the GNU General Public Licence [[9]](https://www.openfoam.com/licensing). The licence does not force users to make modifications publicly available, which means OpenFOAM can be used as the basis of in-house proprietary software [[9]](https://www.openfoam.com/licensing/). That matters for a startup: using OpenFOAM does not automatically force the whole product to be open, but any derivative of OpenFOAM code that is distributed must comply with GPL terms. A clean architecture separates the open mechanics core from proprietary product code.

Basilisk is a free and open-source numerical simulation framework for partial differential equations on adaptive grids. The cough-machine work used Basilisk with volume-of-fluid, octree refinement, and height-function curvature, reaching an equivalent of 16 billion grid cells in principle but only 10 to 100 million in practice through adaptivity [[5]](https://ar5iv.labs.arxiv.org/html/2101.05662/). That level of resolution is not needed for a consumer product. It is needed for research validation of droplet formation.

The most directly reusable sneeze case is Holzmann's OpenFOAM sneezing simulation. It uses DPMFoam, a Lagrangian solver without carrier-phase coupling, with particle distribution based on Han and a manipulated velocity profile with arbitrary fluctuations added while keeping magnitude conserved [[10]](https://holzmann-cfd.com/community/training-cases/sneezing-simulation). It is published under GPLv3 [[10]](https://holzmann-cfd.com/community/training-cases/sneezing-simulation). The case is a training example, not a validated research model. It should be treated as a starting template, not as ground truth.

For audio, VocalSound provides 21,024 crowdsourced recordings of laughter, sighs, coughs, throat clearing, sneezes, and sniffs from 3,365 unique subjects. AudioSet lists 1,200 sneeze annotations. These datasets support detection, not mechanics. They can validate that a sneeze occurred and estimate its timing, but they do not measure airflow, droplet size, or range.

## The Frequency Baseline That Makes Counting Meaningful

A sneeze-counting product needs a baseline, and the classic baseline is small but widely cited. Hansen and Mygind recorded daily sneezes and nose blowing in diary cards over 14 days in 80 hospital employees and medical students who considered themselves free of rhinitis [[11]](https://pubmed.ncbi.nlm.nih.gov/12012947/). More than 95 percent sneezed and blew the nose less than 4 times per day on average, and the authors concluded that it is normal to sneeze and blow the nose less than 4 times daily, while a higher number can be a sign of rhinitis [[11]](https://pubmed.ncbi.nlm.nih.gov/12012947/). They recommended counting sneezes and nose blowing in clinical trials to define the study population [[11]](https://pubmed.ncbi.nlm.nih.gov/12012947/).

This baseline is useful but limited. It is a diary study from 2002, with 80 self-selected hospital workers and students, in one city, with no objective acoustic validation. It measures sneezes plus nose blows combined, not sneezes alone. It does not stratify by season, allergen exposure, air quality, or viral circulation. An open-source model should therefore present the 4-per-day figure as a historical reference, not as a diagnostic threshold, and should invite modern, acoustically validated, demographically diverse replication.

## Proposed Architecture: Three Layers, One Interface

The recommended architecture separates concerns so that each layer can be validated, replaced, and improved independently.

### Layer 1: Reflex and Trigger Model

Inputs: trigger type, trigger intensity, exposure duration, baseline sensitivity, medication, allergy status, time of day, environmental conditions. Outputs: probability of a sneeze in a time window, expected number of sneezes in a bout, and inter-sneeze interval distribution.

This layer is probabilistic, not deterministic. It should be implemented as a Bayesian or point-process model, with priors drawn from the frequency literature and updated by user data. It should never claim that a given trigger will cause a sneeze. It should claim that a given trigger raises the probability of sneezing by an estimated amount, with uncertainty.

### Layer 2: Airflow and Droplet Formation Model

Inputs: mouth and nose geometry, exhaled volume, peak velocity, peak velocity time, duration, spread angles, droplet-size distribution, mucus properties. Outputs: time-resolved velocity field at the mouth, droplet-size and velocity distributions at ejection, and initial droplet positions.

This layer has two implementations. The fast implementation uses the Han particle image velocimetry parameters as default: duration 430 ms, peak velocity time 20 ms, peak velocity 15.9 m/s, gamma-distributed temporal shape, spread angles 15.1 and 15.4 degrees [[2]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/). The research implementation uses Basilisk or OpenFOAM to simulate sheet breakup and droplet formation, with parameters from the cough-machine work [[5]](https://ar5iv.labs.arxiv.org/html/2101.05662/). The fast layer is for apps, education, and hypothesis testing. The research layer is for validation and publication.

### Layer 3: Cloud Transport, Evaporation, and Fallout Model

Inputs: ambient temperature, humidity, ventilation, wind, mask use, head angle, room geometry. Outputs: puff centre and radius over time, droplet trajectories, evaporation and nuclei formation, deposition map, and range statistics with uncertainty.

This layer implements the Bourouiba puff model as the default reduced-order model, with entrainment coefficient 0.24 and drag parameter 0.22, and with droplet evaporation following a D-squared law with non-volatile fraction [[7]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/). It also provides an OpenFOAM Eulerian-Lagrangian implementation for cases where room geometry, ventilation, or mask flow matters [[8]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/). The layer must output percentiles, not just means, because the literature shows substantial variation between realisations, including fast-moving detached portions of the puff that travel farther than the main cloud [[7]](https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/).

## Validation Plan

A credible open-source model must ship with validation, not just code.

| Validation target | Source | Acceptance criterion |
| --- | --- | --- |
| Velocity-time curve | Han particle image velocimetry | Reproduces gamma shape, peak within 20 ms, duration 430 ms within reported range |
| Spread angle | Han particle image velocimetry | Vertical and horizontal angles within 15.1 and 15.4 degrees, plus uncertainty |
| Visible plume distance | Tang shadowgraph | Visible plume front within 0.6 m under shadowgraph conditions, with method noted |
| Droplet-size distribution | Han droplet sizing | Reproduces unimodal and bimodal cases, not just one |
| Droplet velocity | Particle tracking velocimetry | Mean droplet velocity 2 to 5.4 m/s, with fewer than 10 percent above 8 m/s |
| Puff range | Bourouiba puff theory | Centre trajectory matches power-law prediction; farthest extent treated as lower bound |
| Humidity effect | Liu large-eddy simulation | Dry conditions produce more airborne nuclei than humid conditions, directionally and with magnitude reported |
| Mask and head angle | Pendar OpenFOAM | Mask reduces contamination area to about one-third; head bend to about three-quarters, under stated assumptions |

Validation must also include negative tests: the model should fail gracefully when inputs are outside the validated range, and it should warn when extrapolating to children, older adults, people with respiratory disease, or high-wind outdoor conditions, where the underlying studies have little or no data.

## Licensing, Ethics, and Safety

The model should be released under a permissive licence for the new code, such as MIT or Apache 2.0, while clearly separating dependencies that are GPL. OpenFOAM and Basilisk code should not be copied into the repository without licence review. Instead, the repository should depend on them as external tools, with interface code under the permissive licence.

Data licensing must be handled separately. Published parameters can be cited and reimplemented, but raw datasets must not be redistributed unless their licence allows it. VocalSound, AudioSet, and any future user-contributed sneeze audio must be handled under their own licences, with consent, de-identification, and opt-in collection.

Safety framing is non-negotiable. The model is a research and education tool, not a medical device. It must not claim to diagnose allergy, infection, COVID-19, influenza, or any disease from sneeze count, sound, or mechanics. It must not claim that a given sneeze is infectious or non-infectious. It must not provide individual risk scores for transmission. It can provide population-level, scenario-based estimates with uncertainty, such as how far a puff travels under stated conditions, and it must label those as scenario estimates, not predictions for a specific person.

Privacy is equally important. Sneeze audio is biometric-adjacent. If the product collects audio, it must process on-device by default, store only counts and features unless the user explicitly opts into research donation, and allow deletion. The open-source model should include a privacy-preserving reference implementation that demonstrates on-device counting without audio upload.

## What to Build First

The highest-leverage first release is small, not a full computational fluid dynamics suite.

1. A Python package with three modules, reflex, airflow, and puff, with typed inputs, unit tests, and a command-line interface.
2. A parameter library that encodes Han, Tang, Bourouiba, Liu, Pendar, and Hansen values with citations, versioning, and uncertainty ranges.
3. A validation notebook that reproduces the key figures from the literature and fails if the model drifts.
4. A web demo that lets a user vary peak velocity, duration, humidity, mask use, and head angle, and see range, fallout, and airborne fraction as distributions.
5. A contribution guide that specifies how new experimental data can be added, how parameters are versioned, and how validation is run in continuous integration.

This first release is achievable with a small team, does not require a supercomputer, and creates a credible foundation for later work. The high-fidelity Basilisk and OpenFOAM layers can be added as optional research backends once the fast model is validated and used.

## What This Model Cannot Do

The model cannot predict whether a specific person will sneeze at a specific time. It cannot infer viral load from sneeze sound. It cannot distinguish allergic from infectious sneezing from mechanics alone. It cannot replace clinical assessment, testing, or epidemiological surveillance. It cannot provide a safe distance that applies universally, because safe distance depends on ventilation, humidity, mask use, duration of exposure, and pathogen. The model can make these limitations visible, which is itself a contribution, because much public discussion of sneezing treats single numbers as universal truths.

## Conclusion

An open-source sneeze mechanics model is not only possible, it is overdue. The research exists, the parameters exist, the solvers exist, and the datasets exist, but they are scattered across papers, training cases, and disconnected repositories. The value of an open-source project is not to invent new physics. It is to assemble, version, validate, and explain the existing physics in a form that researchers, educators, ventilation engineers, and builders can reuse. Scoped as a modular, probabilistic, validated toolkit, with a fast puff model for everyday use and optional high-fidelity backends for research, the project can be both scientifically honest and practically useful. Scoped as a deterministic predictor of individual sneezes or disease, it would be neither.

## Sources
[1] Rui et al. — [The sneeze reflex in physiological and pathological states: a mini review](https://pmc.ncbi.nlm.nih.gov/articles/PMC12098519/)
[2] Han et al. — [Experimental measurements of airflow features and velocity distribution exhaled from sneeze and speech using particle image velocimetry](https://pmc.ncbi.nlm.nih.gov/articles/PMC8663001/)
[3] Tang et al. — [Airflow Dynamics of Human Jets: Sneezing and Breathing - Potential Sources of Infectious Aerosols](https://journals.plos.org:443/plosone/article/file?id=10.1371/journal.pone.0059970&type=printable)
[4] Han et al. — [Characterizations of particle size distribution of the droplets exhaled by sneeze](https://pubmed.ncbi.nlm.nih.gov/24026469/)
[5] Pairetti et al. — [A numerical cough machine](https://ar5iv.labs.arxiv.org/html/2101.05662)
[6] Bourouiba et al. — [Violent expiratory events: on coughing and sneezing](https://dspace.mit.edu/handle/1721.1/101386)
[7] Liu et al. — [Peering inside a cough or sneeze to explain enhanced airborne transmission under dry weather](https://pmc.ncbi.nlm.nih.gov/articles/PMC8110525/)
[8] Pendar and Pascoa — [Numerical modeling of the distribution of virus carrying saliva droplets during sneeze and cough](https://pmc.ncbi.nlm.nih.gov/articles/PMC8726427/)
[9] OpenCFD — [Licensing](https://www.openfoam.com/licensing)
[10] Holzmann — [Sneezing Simulation](https://holzmann-cfd.com/community/training-cases/sneezing-simulation)
[11] Hansen and Mygind — [How often do normal persons sneeze and blow the nose?](https://pubmed.ncbi.nlm.nih.gov/12012947/)
