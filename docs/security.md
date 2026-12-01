---
description: How hardness assumptions, security games, reductions, and correctness arguments fit together.
---

# Security Games and Reductions

## Four different kinds of statement

| Ingredient | What it specifies | Example |
| --- | --- | --- |
| Hardness assumption | A computational task assumed infeasible | Distinguishing RLWE samples from uniform |
| Security game | The adversary's view, capabilities, and winning condition | Guessing which of two messages was encrypted |
| Security reduction | How a successful adversary yields an algorithm against an assumption | Turning a ciphertext distinguisher into an RLWE distinguisher |
| Correctness argument | When honest computation returns the intended result | Bounding decoded error after rescaling |

A concrete security estimate quantifies the cost of known attacks for a particular parameter set. A security claim also names the construction and the adversary model under which its guarantee holds.

## Distributions, correctness, and indistinguishability

Write $X_\lambda\approx_c Y_\lambda$ if for every probabilistic polynomial-time (PPT) distinguisher $\mathcal D$,

$$
\left|\Pr[\mathcal D(1^\lambda,X_\lambda)=1]
-\Pr[\mathcal D(1^\lambda,Y_\lambda)=1]\right|
\leq\operatorname{negl}(\lambda).
$$

A negligible function is eventually smaller than $1/p(\lambda)$ for every positive polynomial $p$. Computational indistinguishability compares what efficient algorithms can infer from sampled views. Correctness concerns the output of honest computation.

Exact public-key encryption requires, for every admissible $m$,

$$
\Pr\!\left[\operatorname{Dec}_{sk}(\operatorname{Enc}_{pk}(m))=m\right]
\geq1-\delta_{\mathrm{fail}}(\lambda),
$$

over key generation and encryption randomness. For approximate homomorphic encryption, correctness uses an error tolerance $\epsilon$ for a specified circuit and input domain. Here $\mathbf c$ encrypts encodings of $\mathbf m$.

$$
\Pr\!\left[
\left\|\operatorname{Decode}(\operatorname{Dec}_{sk}
(\operatorname{Eval}_{\mathrm{evk}}(f,\mathbf c)))
-f(\mathbf m)\right\|_\infty>\epsilon
\right]\leq\delta_{\mathrm{fail}}.
$$

## The IND-CPA game

Indistinguishability under chosen-plaintext attack (IND-CPA) requires that an adversary cannot distinguish encryptions of two chosen messages with non-negligible advantage.

For public-key encryption, the security game between a challenger and an adversary $\mathcal A$ proceeds as follows:

1. **Setup:** The challenger generates $(pk,sk)\leftarrow\operatorname{KeyGen}(1^\lambda)$ and gives $pk$ to $\mathcal A$.

2. **Encryption queries:** The adversary may query the encryption oracle

    $$
    \mathcal O_{\mathrm{Enc}}(m)
    =\operatorname{Enc}_{pk}(m),
    $$

    which uses fresh randomness for each query.

3. **Challenge:** The adversary submits two admissible messages $m_0,m_1$ of equal length. The challenger samples a uniform bit $b\in\{0,1\}$ and returns the challenge ciphertext

    $$
    c^*\leftarrow\operatorname{Enc}_{pk}(m_b).
    $$

4. **Further encryption queries:** The adversary may continue querying $\mathcal O_{\mathrm{Enc}}$.

5. **Guess:** The adversary outputs a guess $b'\in\{0,1\}$ and wins if $b'=b$.

The encryption oracle is redundant for public-key encryption because the adversary can perform encryption independently using $pk$. No decryption oracle is provided.

The adversary's advantage is defined as

$$
\operatorname{Adv}^{\mathrm{IND\text{-}CPA}}_{\Pi}(\mathcal A)
=\left|\Pr[b'=b]-\frac12\right|.
$$

An encryption scheme $\Pi$ is IND-CPA secure if this advantage is negligible in the security parameter $\lambda$ for every probabilistic polynomial-time (PPT) adversary $\mathcal A$.

An alternative advantage convention measures the difference between the adversary's output probabilities in the two challenge worlds:

$$
\begin{aligned}
&\left|\Pr[b'=1\mid b=1]-\Pr[b'=1\mid b=0]\right|\\
&=2\left|\Pr[b'=b]-\frac12\right|.
\end{aligned}
$$

The two conventions differ by a constant factor of two and yield equivalent security definitions. See also [Boneh and Shoup, Chapter 11](https://crypto.stanford.edu/~dabo/cryptobook/).

## Security reduction

A security reduction constructs, for each PPT adversary $\mathcal A$ against $\Pi$ in a specified game, a PPT algorithm $\mathcal B$ for problem $P$. It uses an instance of $P$ to simulate $\mathcal A$'s view and converts its output into a solution or distinguishing decision. Boneh and Shoup give an example for public-key encryption [@bonehshoup2023, sec. 11.4].

For decisional $P$, a typical bound is

$$
\operatorname{Adv}^{\mathrm{sec}}_{\Pi}(\mathcal A)
\leq L(\lambda)\operatorname{Adv}_{P}(\mathcal B)
+\varepsilon(\lambda).
$$

Here $\lambda$ is the security parameter, $L(\lambda)\geq1$ is a polynomially bounded reduction loss, and $\varepsilon(\lambda)$ is a negligible allowance for simulation error. The advantage $\operatorname{Adv}_{P}$ is the absolute gap in acceptance probabilities under the two distributions of $P$. The proof also accounts for running time and sample or query use.

A non-negligible advantage against $\Pi$ therefore gives a non-negligible advantage against $P$. By contraposition, hardness of $P$ for PPT algorithms implies security of $\Pi$ in the specified game.

### Hybrid arguments

Fix an adversary and an event, and let $p_i$ be its probability in game $G_i$ for $i=0,\ldots,t$. The triangle inequality gives

$$
|p_0-p_t|
\leq\sum_{i=0}^{t-1}|p_i-p_{i+1}|.
$$

Adjacent gaps can be bounded by reductions or by statistical distance. If $t$ is polynomially bounded and one negligible function bounds all adjacent gaps, then the endpoint gap is negligible [@bonehshoup2023, sec. 3.4.1].
