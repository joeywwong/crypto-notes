---
description: Notes on bilinear pairings, Groth16, and the security of approximate homomorphic encryption.
---

# Cryptography Notes

Cryptographic constructions connect algebra to precise security guarantees. These notes develop that connection through two topics: pairing-based zero-knowledge arguments and approximate homomorphic encryption.

The two settings use algebra for different goals. A zero-knowledge argument proves knowledge of $w$ such that $R(x,w)=1$; homomorphic encryption lets an evaluator compute on ciphertexts while the secret key remains with the decryptor:

$$
\begin{aligned}
\operatorname{Verify}(\mathrm{vk},x,\pi)&=1,\\
\operatorname{Decode}\!\left(\operatorname{Dec}_{sk}
 (\operatorname{Eval}_{\mathrm{evk}}(f,\operatorname{Enc}_{pk}(z)))\right)
&\approx f(z).
\end{aligned}
$$

The first line is interpreted through completeness, knowledge soundness, and zero knowledge. The second needs both a numerical-error analysis and a security model for the information an observer receives.

## Zero-knowledge arguments

How can a verifier check a computation without learning its private inputs?

- **[Pairings and bilinear maps](zero-knowledge/pairings.md)** — groups, bilinearity, hidden products, and the algebra used by Groth16.
- **[Groth16](zero-knowledge/groth16.md)** — from arithmetic constraints to a proof of three group elements and a pairing verification equation.

Read the pairing note first; the Groth16 note uses its notation throughout.

## Homomorphic encryption

What changes when decryption returns an approximation, and a computation's result becomes visible?

- **[CKKS](homomorphic-encryption/ckks.md)** — RLWE, SIMD encoding, the encryption and evaluation algorithms, precision, and encrypted linear-model inference.
- **[IND-CPA-D and decryption leakage](homomorphic-encryption/ind-cpa-d.md)** — why ciphertext confidentiality does not settle the security of released results.

## A common foundation

**[Security definitions and reductions](foundations/security.md)** explains how a hardness assumption, a security game, a correctness argument, and a security reduction answer different questions. Start here when reading a claim that a construction is “secure.”

Equations use notation local to each article. References link to original papers, author copies, and implementation documentation. Algebraic derivations are accompanied by the assumptions and error conditions needed to interpret them.
