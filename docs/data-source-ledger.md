# Data sources and provenance

**Source and citation.** OECD (2012), *PISA 2012 Database*, international main-survey student questionnaire, December 2015 public-use release. Accessed 26 November 2026. The country codes in the public file are QCN (Shanghai-China) and TAP (Chinese Taipei). The unit is one sampled student. The extract keeps all records for these two systems, regardless of birth month, questionnaire form or response. [OECD database](https://www.oecd.org/en/data/datasets/pisa-2012-database.html)

| Official input | Use and format | Bytes | SHA-256 |
|---|---|---:|---|
| [INT_STU12_DEC03.zip](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2012-datasets/main-survey/data-sets-in-txt-format/INT_STU12_DEC03.zip) | International questionnaire, fixed-width text member `INT_STU12_DEC03.txt` | 232840934 | `d8144e4585dd5f78632168dbcf65b5e10b7cf5006b7625ecb06445653d567bd9` |
| [PISA2012_SAS_student.sas](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2012-datasets/main-survey/sas-and-spss-control-files/PISA2012_SAS_student.sas) | Official student file layout, including field positions and special codes | 417998 | `5398869a95d69eac9e80c7d5d0ff32d4aa00488094211d8552f82df3e7c74e5f` |

Both inputs are publicly downloadable without a login. `config/sources.json` records their exact URLs, sizes and hashes. The full-archive route caches the files under their official names in `data/raw/` by default. SAS itself is not required.

## From source to output

1. `src/data.py` verifies the official inputs, reads the fixed-width positions from the SAS input specification, scans the archive in source order and exports the 91 listed fields for the two systems. It preserves all original codes and strips field padding. The extract uses CSV with LF line endings and gzip compression. The content checksum applies to the decompressed CSV, independently of gzip headers.
2. Reading the extract constructs month, grade-stage status, weekly hours, participation, female status and ESCS. Questionnaire routing and response status define the samples. The composite public-use key is `CNT + SCHOOLID + STIDSTD`. It is checked for uniqueness. All analysis variables and all weights are already on the same student record.
3. `src/estimation.py` computes the tables. `src/verification.py` checks pilot results and coverage. `src/presentation.py` makes figures and the results note from those same in-memory tables. `run_all.py` coordinates all steps and writes the run log.
4. `verification/extract_sha256.txt` fingerprints the released CSV. `verification/pilot_reference.json` preserves the numerical targets from the original pilot. The distributed extract has 5,177 Shanghai and 6,046 Chinese Taipei records. As the pipeline is deterministic, it uses no random seed.

## Documentation

- OECD (2012), *Student Questionnaire, Form A*, item ST57, question 43(d). The questionnaire asks about weekly time in parent-paid commercial classes across subjects. [Questionnaire](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2012-datasets/main-survey/questionnaires/Student%20Questionnaire%20Form%20A%20PISA%202012.pdf)
- OECD, *Codebook for PISA 2012 Main Study Student Questionnaire*. Contains field labels and the nonresponse categories. [Main-study codebook](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2012-datasets/main-survey/codebooks/Codebook%20for%20student%20questionnaire%20data%20file.pdf)
- OECD (2014), *PISA 2012 Technical Report*. Describes the survey sample, questionnaire rotation and replicate-weight design. [Technical report](https://www.oecd.org/content/dam/oecd/en/about/programmes/edu/pisa/publications/technical-report/PISA-2012-technical-report-final.pdf)
- OECD (2009), *PISA Data Analysis Manual: SPSS, Second Edition*. See the chapter on replicate weights for the Fay BRR variance formula. [Manual](https://www.oecd.org/content/dam/oecd/en/publications/reports/2009/03/pisa-data-analysis-manual-spss-second-edition_g1gh9e4d/9789264056275-en.pdf)

## Data acknowledgement

The bundled study extract was prepared from the OECD public-use data. Credit the OECD source when reproducing or redistributing the data. Carry this acknowledgement requirement through any further sublicensing. The files, transformations and numerical results produced by this replication are the project's secondary analysis. The OECD's data terms apply to the source data. [OECD terms, section 3](https://www.oecd.org/en/about/terms-conditions.html)
