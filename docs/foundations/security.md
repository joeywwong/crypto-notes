---
description: How hardness assumptions, security games, reductions, and correctness arguments fit together.
---

# Security definitions and reductions

A cryptographic security claim needs three ingredients: a precisely defined construction, an adversary model, and a stated guarantee. A mathematical proof about one aspect of a scheme does not automatically establish all of its security properties.

## Four different kinds of statement

| Ingredient | What it specifies | Example |
| --- | --- | --- |
| Hardness assumption | A computational task believed to be infeasible | Distinguishing RLWE samples from uniform samples |
| Security definition | What an adversary sees, can do, and must achieve | Guessing which of two messages was encrypted |
| Security reduction | How a successful attacker yields an algorithm against an assumption | Turning a ciphertext distinguisher into an RLWE distinguisher |
| Correctness argument | Why honest computation returns an intended result | Bounding decoded error after rescaling |

A concrete security estimate asks a further question: how much computation would known attacks require for a particular parameter set? It is neither a definition nor a proof that those attacks are optimal.

## Distributions, correctness, and indistinguishability

Write $X_\lambda\approx_c Y_\lambda$ when every efficient distinguisher has negligible advantage:

$$
\left|\Pr[\mathcal D(1^\lambda,X_\lambda)=1]
-\Pr[\mathcal D(1^\lambda,Y_\lambda)=1]\right|
\leq\operatorname{negl}(\lambda).
$$

This compares distributions of an adversary's view. It does not require the sampled objects to be close as numbers. Conversely, a small numerical difference need not imply computational indistinguishability.

For exact public-key encryption, correctness instead asks that, for every admissible message $m$,

$$
\Pr\!\left[\operatorname{Dec}_{sk}(\operatorname{Enc}_{pk}(m))=m\right]
\geq1-\delta_{\mathrm{fail}}(\lambda),
$$

where the probability includes key generation and encryption randomness. Approximate homomorphic encryption replaces equality by an error condition for a specified circuit and input domain:

$$
\Pr\!\left[
\left\|\operatorname{Decode}(\operatorname{Dec}_{sk}
(\operatorname{Eval}_{\mathrm{evk}}(f,\mathbf c)))
-f(\mathbf m)\right\|_\infty>\epsilon
\right]\leq\delta_{\mathrm{fail}}.
$$

Here $\mathbf c$ encrypts encodings of $\mathbf m$. The tolerance $\epsilon$, failure probability $\delta_{\mathrm{fail}}$, and distinguishing advantage are three separate quantities.

## The IND-CPA experiment

For public-key encryption, a standard single-challenge formulation is:

1. The challenger samples $(pk,sk)\leftarrow\operatorname{KeyGen}(1^\lambda)$ and gives $pk$ to the adversary.
2. The adversary chooses two admissible messages $m_0,m_1$ of equal length.
3. The challenger samples $b\leftarrow\{0,1\}$ and returns $c^*\leftarrow\operatorname{Enc}_{pk}(m_b)$ with fresh randomness.
4. The adversary outputs a guess $b'$.

One convention defines the advantage as

$$
\operatorname{Adv}^{\mathrm{IND\text{-}CPA}}_{\Pi}(\mathcal A)
=\left|\Pr[b'=b]-\frac12\right|.
$$

Security requires negligible advantage for every probabilistic polynomial-time adversary. A function is negligible if it eventually becomes smaller than $1/p(\lambda)$ for every positive polynomial $p$. The public key lets the adversary encrypt additional messages itself; the experiment provides no decryption oracle. See [Boneh and Shoup, Chapter 11](https://crypto.stanford.edu/~dabo/cryptobook/).

Advantage conventions differ by constant factors across papers. A proof must use the same convention on both sides of its bound.

An equivalent two-world view defines $V_b$ as the adversary's complete view when the challenge encrypts $m_b$. For its output bit, the gap is

$$
\left|\Pr[\mathcal A(V_1)=1]-\Pr[\mathcal A(V_0)=1]\right|
=2\left|\Pr[b'=b]-\frac12\right|.
$$

The equality explains the common factor-of-two difference. It assumes the same adversary and a uniform challenge bit.

## What a reduction must supply

A reduction $\mathcal B$ receives an instance of a supposedly hard problem, uses an attacker $\mathcal A$ as a subroutine, and converts its behavior into a solution or distinguishing decision. It must reproduce the attacker's view without possessing information that the hard-problem instance withholds.

A schematic result might look like

$$
\operatorname{Adv}^{\mathrm{IND\text{-}CPA}}_{\Pi}(\mathcal A)
\leq L(\lambda)\operatorname{Adv}^{\mathrm{RLWE}}(\mathcal B)
+\varepsilon(\lambda).
$$

Here $L$ describes a reduction loss and $\varepsilon$ covers explicitly bounded statistical differences or failure events. This is an illustration of a theorem's shape, not a claimed bound for CKKS.

The direction matters: an efficient attack on the construction would give an efficient attack on the assumed hard problem. The conclusion is conditional on that problem being hard and on the experiment accurately modeling the application.

### Hybrid arguments

A hybrid argument introduces intermediate experiments $G_0,\ldots,G_t$ between the real view and a view independent of the challenge bit. The triangle inequality gives

$$
\left|\Pr[G_0=1]-\Pr[G_t=1]\right|
\leq\sum_{i=0}^{t-1}
\left|\Pr[G_i=1]-\Pr[G_{i+1}=1]\right|.
$$

Every adjacent step needs a reason: a reduction, a statistical bound, or identical distributions. Calling a value “random-looking” does not supply that reason.

For example, if each of $t$ hybrid gaps is at most $\varepsilon$, the endpoint gap is at most $t\varepsilon$. More generally, if the endpoint gap is $\delta$, some adjacent gap is at least $\delta/t$. A reduction that must guess that position can lose a factor related to $t$; its running time and advantage must both be accounted for.

## A proof exercise for RLWE-based encryption

To analyze the base encryption underlying [CKKS](../homomorphic-encryption/ckks.md), first fix the ring, modulus, secret and error distributions, encoding, and public information. Then attempt the following outline:

1. Write the real IND-CPA experiment for those exact algorithms.
2. Identify which public-key distributions can be replaced using the specified decisional RLWE assumption.
3. Analyze the challenge-ciphertext distribution; justify every additional replacement required to make it independent of $b$.
4. Account for all distribution differences, failure probabilities, running time, and advantage loss.

Replacing the public key by uniform values does not by itself prove that the challenge ciphertext is uniform. Its randomness and algebraic dependencies still need analysis.

Extending the argument to a homomorphic system also requires handling evaluation keys. Such keys can encrypt functions of the secret key, so their security must be justified by an applicable argument or additional assumption. A proof about fresh ciphertexts does not silently cover every form of key-dependent public material.

## Why the application changes the question

An IND-CPA adversary does not receive decrypted computation results. If a deployment reveals them, its security needs another analysis. [IND-CPA-D](../homomorphic-encryption/ind-cpa-d.md) addresses a restricted result-release setting; a malicious-ciphertext reaction oracle is a different interface again.

Likewise, the [Groth16 verification identity](../zero-knowledge/groth16.md#the-verification-equation) explains how an honest proof passes. Knowledge soundness requires an extraction argument, while zero knowledge requires simulation. These are separate obligations even when they concern the same equation.

When reading a security theorem, identify the adversary's inputs, allowed queries, winning condition, assumptions, parameter restrictions, and proof model before applying its conclusion to a system.
