---
description: A dated guide to CKKS security research, from IND-CPA-D and noise flooding to protocol-level reaction attacks.
---

# CKKS security research

**Literature review date: 21 October 2026.** This is a selected reading guide, not an exhaustive bibliography. Publication dates, preprint dates, and revision dates are distinguished where they affect the reading order.

CKKS security research addresses several different interfaces: ciphertexts, released approximate results, scheme-switching outputs, and application reactions. A result about one interface does not automatically establish or refute security for the others.

## Most recent directly relevant paper verified

**[Reaction Attack on CKKS Deployments with Asymptotically Optimal Query Complexity](https://arxiv.org/abs/2610.21127)** — Song Bian, Hyeongmin Choe, Jiseung Kim, and Changmin Lee. The arXiv v1 was submitted on **15 October 2026**; the record lists acceptance at the 2027 IEEE Symposium on Security and Privacy.

The paper studies a malicious evaluator with public coefficient-to-slot (C2S) evaluation material and access to a client's one-bit validity reaction. Under its deployment and noise-margin conditions, it reports full key recovery with at most $2N$ queries for ternary secrets, and an $O(h\log(N/h))$ sparse-secret variant. Here $N$ is the ring dimension and $h$ is the number of nonzero secret coefficients. The implementation uses Lattigo v6.2.0. [Full text, §III–IV](https://arxiv.org/html/2610.21127v1).

The attack does not break RLWE or ordinary CKKS IND-CPA security. Its crafted ciphertexts lie outside the legitimate evaluation tree required by the IND-CPA-D setting. The useful distinction is the permitted ciphertexts as well as the response interface. [Full text, §I-B](https://arxiv.org/html/2610.21127v1#S1.SS2).

This is the newest directly relevant paper verified for this review, rather than a claim that no newer manuscript exists. Its deployment assumptions should accompany any statement of its attack results.

## A reading path through the literature

### 2017 · The original construction

**Cheon, Kim, Kim, and Song — [Homomorphic Encryption for Arithmetic of Approximate Numbers](https://eprint.iacr.org/2016/421).** ASIACRYPT 2017; preprint first posted in 2016.

Use the [CKKS note](ckks.md) to study RLWE, the concrete algorithms, and error propagation. Read these before treating later result-release attacks as claims about the underlying hardness assumption.

### 2021 · A security model for approximate outputs

**Li and Micciancio — [On the Security of Homomorphic Encryption on Approximate Numbers](https://eprint.iacr.org/2020/1533).** EUROCRYPT 2021, pp. 648–677; preprint first posted in 2020.

Introduces IND-CPA-D and related definitions, and demonstrates passive key recovery from approximate computation results. Read §3 for the security models. The [IND-CPA-D note](ind-cpa-d.md) explains the restricted decryption interface.

### 2022 · Provable output-noise countermeasures

**Li, Micciancio, Schultz, and Sorrell — [Securing Approximate Homomorphic Encryption Using Differential Privacy](https://eprint.iacr.org/2022/816).** CRYPTO 2022.

Develops a transformation from IND-CPA to IND-CPA-D using noise added to released decryption results. The required noise is tied to worst-case error growth. Read the bounds and their hypotheses together; adding an unspecified amount of noise is not the theorem.

### 2024 · When the error estimate is insufficient

**Guo, Nabokov, Suvanto, and Johansson — [Key Recovery Attacks on Approximate Homomorphic Encryption with Non-Worst-Case Noise Flooding Countermeasures](https://www.usenix.org/conference/usenixsecurity24/presentation/guo-qian).** USENIX Security 2024.

Shows key-recovery attacks against countermeasures calibrated with non-worst-case noise estimates. This makes the distinction between a typical numerical-error estimate and a security-relevant bound concrete.

### 2025 · Concrete tradeoffs after noisy decryptions

**Bergamaschi, Costache, Dachman-Soled, Kippen, LaBuff, and Tang — [Revisiting the Security of Approximate FHE with Noise-Flooding Countermeasures](https://link.springer.com/chapter/10.1007/978-3-031-91832-2_4).** PKC 2025, pp. 102–134; [ePrint 2024/424](https://eprint.iacr.org/2024/424).

Analyzes concrete attacks and security estimates as the number of observed decryptions and flooding-noise levels vary. Read it to understand the interaction among precision, query budgets, key refreshing, and attack cost.

### 2026 · Making application assumptions explicit

**Alexandru, Al Badawi, Micciancio, and Polyakov — [Application-Aware Approximate Homomorphic Encryption: Configuring FHE for Practical Use](https://cic.iacr.org/p/2/4/3).** IACR Communications in Cryptology; published 8 January 2026.

Introduces an application-aware model and an application specification language for configuring security guarantees. It connects permitted computations and inputs to usable parameter choices and includes an OpenFHE proof of concept.

### 2026 · Scheme switching is another security boundary

**Santato and Zanotto — [How (not) to Switch FHE Schemes: Framework and Attacks in the IND-CPA-D Model](https://eprint.iacr.org/2026/285).** Preprint, received 17 February 2026; revised 17 June 2026.

Gives a framework for IND-CPA-D security under scheme switching and analyzes CKKS-to-exact-FHE conversions, including a key-recovery proof of concept for the studied CKKS-to-FHEW mechanism. Individual schemes' guarantees do not by themselves prove the composed interface secure.

### 2026 · Approximate multiparty protocols

**Hwang, Hwang, Kim, Lee, and Song — [On the (In)security of Approximate Computation Protocols from CKKS](https://eprint.iacr.org/2025/395).** First posted in 2025; revised 30 September 2026. The ePrint record identifies the venue as ASIACRYPT 2026.

Examines simulation-based security of CKKS-based approximate computation protocols and develops constructions using collaborative sampling. Its protocol-level goals should be distinguished from the confidentiality of a single ciphertext or one released output.

## Questions to carry between papers

| Question | Why it affects the conclusion |
| --- | --- |
| Who sees decoded results? | It determines whether result-release leakage is exposed |
| Which ciphertexts may be decrypted? | Legitimate evaluation and arbitrary manipulation are different adversarial powers |
| What public evaluation material is available? | An attack may rely on specific transforms or switching keys |
| How many observations occur under one key? | Leakage can accumulate across queries |
| Which error bound is proved? | Typical, worst-case, and key-dependent estimates have different uses |
| What is the security target? | IND-CPA, IND-CPA-D, and protocol simulation are distinct claims |

For a first pass, read the original CKKS construction, Li–Micciancio 2021, and the CRYPTO 2022 countermeasure paper in that order. Then choose the later branch matching the interface being analyzed.
