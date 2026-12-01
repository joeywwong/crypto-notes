---
description: The IND-CPA-D model, approximate-decryption leakage, and the scope of noise-flooding countermeasures.
---

# IND-CPA-D and decryption leakage

Li and Micciancio introduced **IND-CPA-D**, written $\mathrm{IND\text{-}CPA}^{D}$, at EUROCRYPT 2021 [@li2021]. The superscript $D$ stands for **decryption**. The game captures what an adversary can learn by observing the decrypted results of legitimate computations on encrypted data.

## Security definition

The challenger fixes a hidden bit $b\in\{0,1\}$ for the whole experiment and gives the adversary the public and evaluation keys. The adversary can make multiple queries to three oracles that share a record of ciphertexts and their ideal messages [@li2021, sec. 3.1, Definition 2].

1. **Encryption** $\mathcal O_{\mathrm{Enc}}$ takes a pair $(m_0,m_1)$, returns an encryption of $m_b$, and records the ciphertext with both messages.
2. **Homomorphic evaluation** $\mathcal O_{\mathrm{Eval}}$ takes a supported function $f$ and indices of recorded ciphertexts. It returns the evaluated ciphertext and records its ideal results $f(\mathbf m_0)$ and $f(\mathbf m_1)$, where $\mathbf m_0$ and $\mathbf m_1$ are the tracked inputs in each world.
3. **Restricted decryption** $\mathcal O_{\mathrm{Dec}}$ takes the index of a recorded ciphertext. It returns the actual decryption only if the two tracked ideal messages agree. A failed check or invalid index returns $\bot$.

For a fresh encryption, the check is $m_0=m_1$. For an evaluated ciphertext, the check is

$$
f(\mathbf m_0)=f(\mathbf m_1).
$$

Requiring identical ideal results prevents the intended plaintext from giving away $b$. The security question is whether the actual decryption responses, together with the rest of the transcript, reveal which world was used.

Let $V_b$ be the adversary's complete view in world $b$. The distinguishing advantage is

$$
\operatorname{Adv}^{\mathrm{IND\text{-}CPA}^{D}}(\mathcal A)
=\left|\Pr[\mathcal A(V_0)=1]-\Pr[\mathcal A(V_1)=1]\right|.
$$

The scheme is secure if this advantage is negligible in the security parameter $\lambda$ for every probabilistic polynomial-time adversary $\mathcal A$.

## Comparison with IND-CPA and IND-CCA

| Security notion | Decryption oracle | Permitted decryption queries |
| --- | --- | --- |
| IND-CPA | None | None |
| IND-CPA-D | Restricted | Tracked encryptions and evaluations whose ideal results agree in both worlds |
| IND-CCA1 | Chosen ciphertext | Adversary-selected ciphertexts before the challenge |
| IND-CCA2 | Chosen ciphertext | Adversary-selected ciphertexts before and after the challenge, excluding the challenge ciphertext itself |

IND-CPA-D implies IND-CPA and can be strictly stronger for approximate homomorphic encryption. Its decryption oracle models the release of results from legitimate computations. IND-CCA oracles let the adversary submit ciphertexts directly, subject to the rules in the table.

## IND-CPA-D security of CKKS

In [CKKS](ckks.md), decryption and decoding at scale $\Delta$ give an approximation $\widetilde{\mathbf z}$ of the intended result $\mathbf z$.

$$
\widetilde{\mathbf z}
=\operatorname{Decode}_{\Delta}(\operatorname{Dec}_s(c))
=\mathbf z+\boldsymbol\eta.
$$

If the intended result is known, the difference $\boldsymbol\eta=\widetilde{\mathbf z}-\mathbf z$ exposes the approximation error. That error can carry information about the secret key. Li and Micciancio demonstrated passive key recovery from approximate decryption results in unmodified CKKS [@li2021].

## Noise flooding

Noise flooding adds fresh protective noise $\boldsymbol\nu$ before releasing the decryption output. At the level of decoded values, the released result has the form

$$
\widehat{\mathbf z}=\mathbf z+\boldsymbol\eta+\boldsymbol\nu.
$$

Li et al. proved IND-CPA-D security for a modified CKKS decryption procedure using Gaussian noise calibrated to a worst-case bound on computation error. Their concrete bounds also account for the number of decryption queries. The added noise reduces numerical precision [@li2022, sec. 4].

## References
