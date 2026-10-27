---
description: The IND-CPA-D model, approximate-decryption leakage, and the scope of noise-flooding countermeasures.
---

# IND-CPA-D and decryption leakage

Ordinary IND-CPA security protects the confidentiality of ciphertexts in an experiment without decryption access. Approximate homomorphic encryption needs an additional question: what becomes visible when a legitimate computation's approximate result is released?

Li and Micciancio introduced **IND-CPA-D**, also written $\mathrm{IND\text{-}CPA}^{D}$, in [*On the Security of Homomorphic Encryption on Approximate Numbers*](https://eprint.iacr.org/2020/1533). The preprint appeared in December 2020; the paper was published at EUROCRYPT 2021. It is a later security notion, absent from the original 2017 CKKS paper.

## Why a small error can carry information

If a known computation should return $y$ but the application reveals

$$
\widetilde y=y+\eta,
$$

the observer can calculate $\eta=\widetilde y-y$. Numerical smallness does not imply statistical independence from the key.

For an algebraic illustration, write a two-component ciphertext as $(c_0,c_1)$ with a raw decryption relation

$$
v=c_0+c_1s\pmod q.
$$

If the complete, exact ring element $v$ were disclosed and $c_1$ were invertible, then

$$
s=c_1^{-1}(v-c_0)\pmod q.
$$

An actual decoded CKKS result generally does **not** expose that full exact ring element. The identity illustrates why secret-dependent decryption information matters; a real key-recovery analysis must handle approximation, encoding, available slots, and the permitted observations.

Li and Micciancio demonstrated practical passive key-recovery attacks using approximate outputs of legitimate computations. This does not contradict a ciphertext indistinguishability guarantee whose experiment withholds those outputs. [EUROCRYPT 2021 paper](https://link.springer.com/chapter/10.1007/978-3-030-77870-5_23).

## The restricted decryption interface

The conceptual two-world picture extends the [IND-CPA experiment](../foundations/security.md#the-ind-cpa-experiment):

1. Encryption queries introduce paired plaintexts for worlds $b=0$ and $b=1$; the experiment returns the ciphertext for the selected world.
2. Homomorphic evaluation produces ciphertexts from previously registered ciphertexts, tracking the corresponding ideal plaintext computation in both worlds.
3. Decryption-result queries are allowed on legitimate ciphertexts under the model's admissibility conditions. In particular, the ideal result must agree between the two worlds.

Writing the paired input vectors as $\mathbf m_0,\mathbf m_1$, the result-equality condition has the form

$$
f(\mathbf m_0)=f(\mathbf m_1).
$$

This excludes learning the challenge bit simply because the intended result differs. The question is whether **the approximate output distributions** nevertheless reveal which world was used. This is a conceptual description; the paper's §3 supplies the formal oracle bookkeeping and definition. [Li and Micciancio](https://eprint.iacr.org/2020/1533).

Let $V_b$ include the public material, ciphertexts, and allowed decryption responses in world $b$. The security goal can be expressed as

$$
V_0\approx_c V_1,
\qquad
\operatorname{Adv}^{D}(\mathcal A)
=\left|\Pr[\mathcal A(V_1)=1]-\Pr[\mathcal A(V_0)=1]\right|.
$$

Even when the ideal output is the same value $y$, the released result may have the form $y+\eta_b$. Equality of $y$ does not imply equality, or indistinguishability, of the error distributions $\eta_0$ and $\eta_1$. The security experiment must cover the entire permitted transcript rather than just its intended plaintext outputs.

Legitimacy is essential: the experiment does not provide decryption of arbitrary attacker-crafted ciphertexts. The authors explicitly distinguish this interface from chosen-ciphertext decryption access. [Published paper, note 2](https://link.springer.com/chapter/10.1007/978-3-030-77870-5_23#Fn2).

## Comparing observation models

| Model | What the adversary can observe or request | Main restriction |
| --- | --- | --- |
| IND-CPA | Challenge ciphertexts and public computations | No decryption oracle |
| IND-CPA-D | Approximate results of tracked legitimate ciphertexts | Admissible queries and matching ideal outputs |
| IND-CCA2 | Decryption of adversarially selected ciphertexts | The challenge ciphertext itself cannot be queried |
| Deployment reaction model | An application's accept/reject behavior after decryption | Defined by the deployment, not by a universal oracle |

The amount of information in a response is only one dimension. Which ciphertexts may be submitted, query ordering, query count, and adaptivity also matter. A one-bit response on malicious ciphertexts need not be covered by a theorem about richer responses on legitimate ciphertexts.

## Countermeasures and their proof conditions

[Li, Micciancio, Schultz, and Sorrell, CRYPTO 2022](https://eprint.iacr.org/2022/816) give a differential-privacy-based transformation targeting IND-CPA-D security. It post-processes decryption output with appropriately calibrated noise, using worst-case computation-error bounds. They also show why adapting the noise merely to the error actually present in a particular ciphertext can be insecure.

At the output level, the idea is

$$
\widehat y=f(x)+\eta+\nu,
$$

where $\nu$ is additional protective noise. The security argument concerns the **distribution** of released outputs and the allowed observations, not just whether $\nu$ is usually larger than $\eta$.

Parameters must match the theorem's error bounds, failure probabilities, and query budget. Additional noise also reduces useful numerical precision. A heuristic noise estimate adequate for predicting ordinary computation error need not provide the bound required for a confidentiality theorem.

The [2024 USENIX Security attacks](https://www.usenix.org/conference/usenixsecurity24/presentation/guo-qian) specifically analyze weaknesses in countermeasures based on non-worst-case noise estimation. This does not refute a theorem whose worst-case requirements were not met.

### A scalar calculation for output noise

A simple Gaussian calculation illustrates what calibrated noise can accomplish. Fix two scalar errors $\eta_0,\eta_1$ for the same intended output $y$, and release

$$
Y_b=y+\eta_b+\nu,\qquad \nu\sim\mathcal N(0,\tau^2).
$$

The total variation distance between these equal-variance Gaussian distributions is

$$
\operatorname{TV}(Y_0,Y_1)
=2\Phi\!\left(\frac{|\eta_0-\eta_1|}{2\tau}\right)-1
\leq\frac{|\eta_0-\eta_1|}{\sqrt{2\pi}\,\tau},
$$

where $\Phi$ is the standard normal cumulative distribution function. The inequality follows by integrating its density, whose maximum is $1/\sqrt{2\pi}$. If both errors satisfy $|\eta_b|\leq E$, then

$$
\operatorname{TV}(Y_0,Y_1)
\leq\min\!\left\{1,\frac{2E}{\sqrt{2\pi}\,\tau}\right\}.
$$

This is a fixed-center, one-dimensional illustration rather than a full CKKS security proof. A theorem for actual releases must handle vectors, random errors, public-key information, adaptive queries, finite-precision output, and exceptional events.

For example, if each next response has conditional distance at most $\delta$ under every compatible prior transcript, a $q$-step hybrid argument gives a transcript-distance bound of $q\delta$. A useful single-response bound therefore does not automatically justify unlimited observations under one key. The [CRYPTO 2022 analysis](https://eprint.iacr.org/2022/816) supplies scheme-specific proof conditions beyond this elementary calculation.

## What remains outside the guarantee

IND-CPA-D is a security target for a particular interface. It does not automatically establish a whole protocol's simulation security, authorize arbitrary decryption queries, or cover every observable abort and validity check. Those interfaces require their own analysis.

The [CKKS note](ckks.md) develops the encryption and evaluation algorithms behind these observations. Read it together with [Security definitions and reductions](../foundations/security.md) to distinguish the numerical properties of the construction from the information protected by a security theorem.
