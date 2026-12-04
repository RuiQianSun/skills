# Further reading

Cited from memory; check years and venues before quoting formally.

| Step of the process | Reading |
|---|---|
| Blocking data checks | Breck et al., "The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction" (Google, 2017); Schelter et al., "Automating Large-Scale Data Quality Verification" (VLDB 2018, Amazon Deequ); Breck, Polyzotis et al., "Data Validation for Machine Learning" (SysML 2019) |
| Errors come from data meaning | Sculley et al., "Hidden Technical Debt in Machine Learning Systems" (NeurIPS 2015); Li et al., BIRD text-to-SQL benchmark (2023): model accuracy drops on messy real databases that need knowledge of what values mean |
| Checks in a pipeline, definitions as code | The DataOps Manifesto; Bergh, Benghiat and Strod, *The DataOps Cookbook*; dbt tests and the dbt Semantic Layer; SQLFluff |
| Independent second pass | Silberzahn et al., "Many Analysts, One Data Set" (2018): 29 teams reached different answers from the same data |
| Plan before the pull | Simmons, Nelson and Simonsohn, "False-Positive Psychology" (2011); Gelman and Loken, "The Garden of Forking Paths" (2013); Nosek et al., "The Preregistration Revolution" (PNAS 2018) |
| No future data | Kapoor and Narayanan, "Leakage and the Reproducibility Crisis in ML-based Science" (Patterns 2023); Kaufman et al., "Leakage in Data Mining" (KDD 2011) |
| Seasonal naive benchmark | Hyndman and Athanasopoulos, *Forecasting: Principles and Practice* |
| Mutation and metamorphic tests | Jia and Harman, mutation testing survey (IEEE TSE 2011); Chen et al., "Metamorphic Testing: A Review of Challenges and Opportunities" (ACM Computing Surveys 2018) |
| Every number from code | Wilson et al., "Good Enough Practices in Scientific Computing" (PLOS Comp Bio 2017); Gentzkow and Shapiro, "Code and Data for the Social Sciences" |
| A model checking itself is not a check | Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet" (2023) |
| Controls, then exceptions only | COSO Internal Control framework; SOX 404 testing of control design and operating effectiveness |
