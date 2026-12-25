[date of submission]

Dear Editor,

We submit "Measuring and reducing hallucination in language models: a systematic map of metrics and mitigation methods" for consideration as a survey article in ACM Computing Surveys.

Language models produce fluent text that the input or the world does not support. Studies of this failure grew from 82 in 2022 to 5,884 in 2026 in our data, and two kinds of work make up that growth: metrics that score hallucination, and methods that reduce it. The seven surveys we read organize the field by taxonomy and report no replicable search. Systematic reviews of the topic exist, and the seven we compare in Section 2 include between 9 and 253 studies. None of the seven counts studies by metric and mitigation together.

The manuscript is a systematic mapping study that follows PRISMA 2020. We searched Scopus, Web of Science, IEEE Xplore, the ACM Digital Library, the ACL Anthology, and arXiv, and added citation searching from four surveys. The searches returned 55,740 records, and title and abstract screening left 12,291 studies. We classified each study along seven fields of a fixed codebook. The codebook doubles as a taxonomy of four metric groups and four mitigation families, each with a residual group, and three evaluation levels, and Section 2 defines every value with an example.

The map adds counts at a larger scale. Of the classified studies, 53% propose or evaluate a mitigation method only, 17% a metric only, and 24% both. Retrieval and grounding appears in 40% of studies and abstention and refusal in 3%. Seventy percent of abstracts name no model. Section 6 turns these counts into directions for six kinds of reader.

The paper states its limits. A local model (Gemma 4 26B) classified the studies from titles and abstracts, and three of the seven fields fall below the agreement gate of kappa 0.60 that we set against a 100-record reference; we report those fields as not validated. A full-text check of 30 reports changed at least one field for 28 of them. Human checks of the screening covered less than the protocol planned: no person checked a random sample of the Claude exclusions in citation searching or in most of the second database stratum, where a second AI tool screened samples instead. The counts describe what abstracts state, not how well any method works.

We registered the protocol in the Open Science Framework (DOI 10.17605/OSF.IO/UFP6Q) before searching. We later changed the design from a review with extracted results to a mapping study, and the Method section names that change as a deviation. We will release the search strings, screening decisions, codebook, classifications, prompts, and scripts. Claude screened titles and abstracts and Gemma classified the included reports; the declarations section describes both uses.

The manuscript is not under consideration elsewhere and has not been published before.

Sincerely,

Pierre Dantas (corresponding author, pierre.dantas@gmail.com)
Ronaldo Ribeiro Goldschmidt (ORCID 0000-0003-1688-0586)
Instituto Militar de Engenharia (IME), Rio de Janeiro, Brazil
