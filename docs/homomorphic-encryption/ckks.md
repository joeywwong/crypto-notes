---
description: The CKKS scheme from RLWE and canonical embedding to encryption, relinearization, rescaling, rotations, and encrypted machine learning.
---

# CKKS

CKKS supports approximate arithmetic on encrypted vectors of real or complex numbers. For packed real-valued data, three fundamental ciphertext operations are slotwise addition, slotwise multiplication, and cyclic slot rotation. The decryptor holds a secret key, while an evaluator uses public evaluation material to perform these operations. For an admissible computation $f$, the goal is

$$
\operatorname{Decode}_{\Delta_{\mathrm{out}}}
\!\left(\operatorname{Dec}_{s}
\bigl(\operatorname{Eval}_{\mathrm{evk}}(f,\mathbf c)\bigr)\right)
=f(\mathbf z)+\boldsymbol\eta,
$$

where $\mathbf c$ encrypts an encoding of $\mathbf z$ and $\boldsymbol\eta$ is the accumulated approximation error. Precision, multiplicative depth, and ciphertext security must be analyzed together.

The presentation below uses a power-of-two cyclotomic ring and a two-component RLWE encryption scheme. It describes the algebra of CKKS; the gadget decomposition used for relinearization is an explanatory variant. RNS implementations use optimized modulus chains and key-switching algorithms. The starting references are the original CKKS paper [@cheon2017] and its full RNS variant [@cheon2019rns].

## Rings, moduli, and notation

For a power-of-two $N$, define

$$
\mathcal R=\mathbb Z[X]/(X^N+1),\qquad
\mathcal R_Q=\mathcal R/Q\mathcal R.
$$

The relation $X^N=-1$ makes multiplication a negacyclic polynomial convolution. An element of $\mathcal R_Q$ is represented by $N$ coefficients modulo $Q$. A modulus chain takes the form

$$
Q_\ell=\prod_{j=0}^{\ell}q_j,
\qquad Q_\ell=q_\ell Q_{\ell-1}.
$$

At level $\ell$, a ciphertext lies in $\mathcal R_{Q_\ell}^2$. Its **scale** $\Delta$ describes the relation between an encoded polynomial and the numerical values in its slots. Level and scale are different pieces of information.

| Symbol | Meaning |
| --- | --- |
| $N$ | Ring dimension; ordinary complex packing has $S=N/2$ slots |
| $Q_\ell$ | Ciphertext modulus at the current level |
| $\Delta$ | Encoding or ciphertext scale |
| $s,u$ | Small secret and ephemeral encryption polynomials |
| $e,e_0,e_1$ | Error polynomials sampled from specified distributions |
| $[a]_Q$ | Coefficientwise centered representative modulo $Q$ |

RNS represents a polynomial modulo $Q_\ell$ through its residues modulo the $q_j$. For NTT-friendly primes, polynomial multiplication can be performed efficiently in each residue ring. These representation choices do not change the plaintext-slot meaning of the ciphertext [@cheon2019rns].

## RLWE: noisy equations with ring structure

CKKS uses the [non-dual RLWE formulation](../hardness-assumptions.md#dual-and-non-dual-rlwe-formulations), with secret and error distributions chosen for the construction. For a fixed secret $s\in\mathcal R_Q$, a sample has the form

$$
a\overset{\$}{\leftarrow}\mathcal R_Q,\qquad e\leftarrow\chi,\qquad
(a,b)=(a,as+e)\pmod Q.
$$

Multiple samples use the same $s$, with fresh independent $a$ and $e$. **Search RLWE** asks for the secret. **Decisional RLWE** asks whether the samples can be distinguished from independent uniform pairs. For $t$ samples, write

$$
\begin{aligned}
\mathcal L_{s,\chi}^{(t)}
 &=\bigl((a_i,a_i s+e_i)\bigr)_{i=1}^{t},\\
\mathcal U^{(t)}
 &=\bigl((a_i,v_i)\bigr)_{i=1}^{t},
\end{aligned}
$$

with uniform $a_i,v_i\in\mathcal R_Q$. A decisional advantage is

$$
\operatorname{Adv}^{\mathrm{RLWE}}(\mathcal D)
=\left|\Pr[\mathcal D(\mathcal L_{s,\chi}^{(t)})=1]
-\Pr[\mathcal D(\mathcal U^{(t)})=1]\right|,
$$

where the experiment also samples $s$ from the specified secret distribution.

Without error, any sample with invertible $a$ reveals $s=a^{-1}b$. With error, this calculation gives $s+a^{-1}e$ modulo $Q$; multiplication by $a^{-1}$ does not generally preserve the smallness of $e$. The problem becomes a structured noisy linear system rather than ordinary exact linear algebra.

The ring structure supplies efficiency, but it is also part of the assumption. The foundational RLWE reductions concern precisely defined number fields, error distributions, and parameter regimes [@lyubashevsky2013rings]. The coefficient-ring notation here is a convenient presentation for power-of-two cyclotomics, not a statement that all small-secret distributions inherit every reduction unchanged.

Concrete security depends on the full parameter set, including the largest moduli exposed by evaluation keys. Increasing $Q$ at fixed $N$ to support more computation can reduce the estimated cost of lattice attacks. Small or sparse secret choices also require their own parameter analysis.

## Encoding vectors through the canonical embedding

Let $\zeta=\zeta_{2N}=\exp(\pi i/N)$. The roots of $X^N+1$ are $\zeta^{2j+1}$ for $0\leq j<N$. The canonical embedding evaluates a polynomial at these roots:

$$
CE(a)=\bigl(a(\zeta^{2j+1})\bigr)_{j=0}^{N-1}.
$$

For a real-coefficient polynomial, conjugate roots yield conjugate values. Only $S=N/2$ complex coordinates are independent. Let $\pi$ select one coordinate from each conjugate pair, and let $\pi^{-1}$ fill in the conjugates.

For $\mathbf z\in\mathbb C^S$, encoding at scale $\Delta$ can be written as

$$
m=\operatorname{Encode}_{\Delta}(\mathbf z)
=\left\lfloor\Delta\,CE^{-1}(\pi^{-1}(\mathbf z))\right\rceil_{\mathcal R},
$$

where the inverse embedding is taken over real-coefficient polynomials and $\lfloor\cdot\rceil_{\mathcal R}$ rounds coefficients to integers. Decoding is

$$
\operatorname{Decode}_{\Delta}(m)=\Delta^{-1}\pi(CE(m)).
$$

Evaluation preserves addition and multiplication:

$$
CE(a+b)=CE(a)+CE(b),\qquad
CE(ab)=CE(a)\odot CE(b).
$$

Here $\odot$ denotes componentwise multiplication. This is why one polynomial ciphertext supports SIMD arithmetic on many slots. The exact embedding is a ring homomorphism; integer rounding makes the numerical encoding approximate.

Define the canonical norm by

$$
\|a\|_{\mathrm{can}}=\max_j|a(\zeta^{2j+1})|.
$$

Coefficient rounding contributes at most $1/2$ per coefficient, so a simple, conservative bound is

$$
\|\operatorname{Decode}_{\Delta}(m)-\mathbf z\|_\infty
\leq \frac{N}{2\Delta}.
$$

This bound follows directly from the triangle inequality at roots of unit magnitude. It is an elementary worst-case bound, not a prediction of typical encoding error.

## Key generation, encryption, and decryption

Sample a small secret $s$, a uniform $a\in\mathcal R_{Q_L}$, and an error $e\leftarrow\chi$. Set

$$
sk=s,\qquad pk=(b,a),\qquad b=-as+e\pmod{Q_L}.
$$

The sign convention is chosen so that decryption uses $c_0+c_1s$. To encrypt an encoded polynomial $m$, sample a small ephemeral $u$ and fresh errors $e_0,e_1$, then compute

$$
\begin{aligned}
c_0&=bu+e_0+m\pmod{Q_L},\\
c_1&=au+e_1\pmod{Q_L}.
\end{aligned}
$$

The secret-key phase is

$$
\begin{aligned}
c_0+c_1s
&=m+(b+as)u+e_0+e_1s\\
&=m+eu+e_0+e_1s\pmod{Q_L}.
\end{aligned}
$$

Thus $\operatorname{Dec}_s(c)=[c_0+c_1s]_{Q_L}$ is a noisy encoded message. If the phase does not wrap modulo $Q_L$, decoding returns the intended vector plus error. A sufficient no-wrap condition is

$$
\|m+e_{\mathrm{enc}}\|_{\mathrm{coef},\infty}<Q_L/2,
\qquad e_{\mathrm{enc}}=eu+e_0+e_1s.
$$

The coefficient norm controls modular wraparound; the canonical norm controls slot error. For example, $\|e_{\mathrm{enc}}\|_{\mathrm{can}}\leq E$ gives

$$
\|\operatorname{Decode}_{\Delta}(\operatorname{Dec}_s(c))
-\mathbf z\|_\infty
\leq\frac{N/2+E}{\Delta}.
$$

This is an algebraic correctness calculation. A confidentiality proof must additionally justify the public-key, challenge-ciphertext, and evaluation-key distributions under explicit assumptions.

## Addition and multiplication

For ciphertexts at compatible levels and scales, addition is componentwise:

$$
c^{\mathrm{add}}=(c_0+d_0,c_1+d_1)\pmod{Q_\ell}.
$$

If their phases are $m_1+e_1$ and $m_2+e_2$, the new phase is $m_1+m_2+e_1+e_2$. At a common scale, this represents a slotwise sum.

Multiplication first produces three components:

$$
\begin{aligned}
t_0&=c_0d_0,\\
t_1&=c_0d_1+c_1d_0,\\
t_2&=c_1d_1.
\end{aligned}
$$

They decrypt with the extended secret $(1,s,s^2)$:

$$
t_0+t_1s+t_2s^2
=(m_1+e_1)(m_2+e_2).
$$

The message becomes $m_1m_2$, the scale becomes $\Delta_1\Delta_2$, and the error before key switching is

$$
e_{\mathrm{mult}}=m_1e_2+m_2e_1+e_1e_2.
$$

Using submultiplicativity of the canonical norm gives

$$
\|e_{\mathrm{mult}}\|_{\mathrm{can}}
\leq\|m_1\|_{\mathrm{can}}E_2
+\|m_2\|_{\mathrm{can}}E_1+E_1E_2.
$$

Large intermediate values amplify error. Normalizing an ML model's input domain therefore helps both polynomial approximation and numerical error control.

## Relinearization and evaluation keys

Relinearization converts the three-component product back to two components. In a simple gadget-based presentation, decompose

$$
t_2=\sum_{j=0}^{J-1}B^j d_j\pmod{Q_\ell}
$$

into small digit polynomials $d_j$. Evaluation keys satisfy

$$
\mathrm{rlk}_{j,0}+\mathrm{rlk}_{j,1}s
=B^j s^2+\epsilon_j\pmod{Q_\ell}.
$$

For example, they can be formed as $\mathrm{rlk}_j=(-a_js+B^js^2+\epsilon_j,a_j)$. Set

$$
(c'_0,c'_1)=(t_0,t_1)+\sum_j d_j\,\mathrm{rlk}_j.
$$

Then

$$
c'_0+c'_1s=t_0+t_1s+t_2s^2+\sum_jd_j\epsilon_j.
$$

The last sum is key-switching error. Relinearization reduces ciphertext size; it does not reduce the scale. Practical implementations use more efficient RNS or hybrid variants, so the displayed keys are not a library serialization format.

These keys contain encryptions of secret-dependent values such as $s^2$. Their security needs an applicable evaluation-key argument or assumption; it does not follow simply by citing a fresh-message IND-CPA experiment.

## Rescaling and level management

After multiplication, the scale often needs to be brought back near its working value. Dropping $q_\ell$ from the modulus chain performs a rescale of the form

$$
c_i^{\mathrm{new}}
=\left[\left\lfloor\frac{c_i}{q_\ell}\right\rceil\right]_{Q_{\ell-1}},
\qquad
\Delta_{\mathrm{new}}=\frac{\Delta_1\Delta_2}{q_\ell}.
$$

Using compatible coefficient representatives, write the rounding polynomials as $\xi_0,\xi_1$. The new phase satisfies

$$
D_s(c^{\mathrm{new}})
\equiv\frac{m+e}{q_\ell}+\xi_0+\xi_1s
\pmod{Q_{\ell-1}},
$$

where $D_s$ denotes the decryption phase and the relation is interpreted in the real-coefficient ring modulo $Q_{\ell-1}$. Consequently,

$$
E_{\mathrm{new}}
\leq\frac{E}{q_\ell}+\|\xi_0+\xi_1s\|_{\mathrm{can}}.
$$

Both the message scale and the inherited error are divided; rounding adds new error. If $\Delta_1\approx\Delta_2\approx\Delta$ and $q_\ell\approx\Delta$, the new scale is again near $\Delta$.

Ciphertext addition requires compatible moduli and numerical scales. Merely assigning the same scale metadata to two differently scaled phases changes their interpretation; it does not algebraically align them. Implementations schedule modulus alignment, plaintext multiplications, and rescaling to preserve the intended values.

## Rotations and packed linear algebra

### Homomorphic rotations

A homomorphic rotation cyclically shifts the values packed into a ciphertext. Let $c$ be a ciphertext encrypting a vector

$$
\mathbf z=(z_0,z_1,\ldots,z_{S-1}).
$$

A left rotation by $r$ slots, denoted by $\operatorname{Rot}_r(c)$, produces a ciphertext encrypting

$$
\operatorname{rot}_r(\mathbf z)
=(z_r,\ldots,z_{S-1},z_0,\ldots,z_{r-1}).
$$

For example,

$$
(1,2,3,4)
\xrightarrow{\operatorname{rot}_1}
(2,3,4,1).
$$

In CKKS, slot rotations are realized through Galois automorphisms. For odd $k$, the automorphism

$$
\kappa_k:a(X)\longmapsto a(X^k)
\pmod{X^N+1}
$$

permutes the embedding coordinates. Suitable choices of $k$ implement cyclic slot rotations under the chosen slot ordering.

Applying the automorphism to a ciphertext $c=(c_0,c_1)$ produces

$$
c'=(\kappa_k(c_0),\kappa_k(c_1)),
$$

which decrypts under the transformed secret key $\kappa_k(s)$. A rotation key is used to switch the ciphertext back to the original secret key $s$.

While homomorphic addition and multiplication operate slotwise, rotations enable computations across different slots.

### Slot summation

Given a ciphertext $c$ encrypting a vector

$$
\mathbf z=(z_0,z_1,\ldots,z_{S-1}),
$$

the objective is to homomorphically compute the sum

$$
y=\sum_{i=0}^{S-1}z_i.
$$

Since homomorphic addition operates slotwise, rotations are required to accumulate values from different slots.

#### Naive slot summation

A straightforward approach is to rotate the original ciphertext by every possible nonzero offset and add the resulting ciphertexts

$$
c_{\mathrm{sum}}
=\sum_{i=0}^{S-1}\operatorname{Rot}_i(c),
$$

where $\operatorname{Rot}_0(c)=c$.

For example, consider a ciphertext with four slots containing $(z_0,z_1,z_2,z_3)$. Ignoring CKKS approximation errors, the computation at the slot level is

$$
\begin{aligned}
&\phantom{+}(z_0,z_1,z_2,z_3)\\
&+(z_1,z_2,z_3,z_0)\\
&+(z_2,z_3,z_0,z_1)\\
&+(z_3,z_0,z_1,z_2)\\
&=(y,y,y,y),
\end{aligned}
$$

where

$$
y=z_0+z_1+z_2+z_3.
$$

For $S$ slots, the naive approach requires $S-1$ rotations and $S-1$ additions, for a total operation count of

$$
\Theta(S).
$$

#### Logarithmic slot summation

The number of homomorphic operations can be reduced by exploiting Single Instruction, Multiple Data (SIMD) packing and reusing intermediate partial sums. This approach is based on repeated doubling [@halevi2014, sec. 4.1].

For $S=2^k$ slots, let $h_0=c$. The summation is computed recursively as

$$
h_{j+1}
=h_j+\operatorname{Rot}_{2^j}(h_j),
\qquad 0\leq j<k.
$$

After each iteration, the number of original values accumulated in each slot doubles.

More precisely, the $i$\-th slot of $h_j$ approximates

$$
\sum_{t=0}^{2^j-1}z_{(i+t)\bmod S}.
$$

After $k=\log_2 S$ iterations, every slot contains an approximation of the sum of all original values.

For the four-slot example, the first iteration rotates the original ciphertext by one slot and performs a slotwise addition

$$
\begin{aligned}
h_1&=h_0+\operatorname{Rot}_1(h_0).
\end{aligned}
$$

At the slot level,

$$
\begin{aligned}
&\phantom{+}(z_0,z_1,z_2,z_3)\\
&+(z_1,z_2,z_3,z_0)\\
&=(z_0+z_1,z_1+z_2,z_2+z_3,z_3+z_0).
\end{aligned}
$$

The second iteration rotates the intermediate ciphertext by two slots

$$
h_2=h_1+\operatorname{Rot}_2(h_1).
$$

Thus,

$$
\begin{aligned}
&\phantom{+}(z_0+z_1,z_1+z_2,z_2+z_3,z_3+z_0)\\
&+(z_2+z_3,z_3+z_0,z_0+z_1,z_1+z_2)\\
&=(y,y,y,y).
\end{aligned}
$$

The logarithmic approach requires only $\log_2 S$ rotations and $\log_2 S$ additions. Therefore, the number of homomorphic operations is reduced from $\Theta(S)$ to

$$
\Theta(\log S).
$$

#### Computational complexity

Let $T_{\mathrm{add}}$ and $T_{\mathrm{rot}}$ denote the execution time of a ciphertext addition and rotation, respectively.

Assuming sequential execution, uniform operation costs, and the availability of rotation keys for the required offsets, the execution times of the naive and logarithmic approaches can be expressed as

$$
T_{\mathrm{naive}}
=(S-1)(T_{\mathrm{add}}+T_{\mathrm{rot}})
$$

and

$$
T_{\mathrm{log}}
=\log_2 S\,(T_{\mathrm{add}}+T_{\mathrm{rot}}).
$$

Under this model, the theoretical speedup is

$$
\frac{T_{\mathrm{naive}}}{T_{\mathrm{log}}}
=\frac{S-1}{\log_2 S}.
$$

| Property | Naive | Logarithmic |
|--------|--------|--------|
| Rotations | $S-1$ | $\log_2 S$ |
| Additions | $S-1$ | $\log_2 S$ |
| Multiplications | 0 | 0 |
| Multiplicative depth | 0 | 0 |
| Operation complexity | $\Theta(S)$ | $\Theta(\log S)$ |

For example, with $S=4096$ slots, the naive approach requires 4095 rotations and 4095 additions, whereas the logarithmic approach requires only 12 rotations and 12 additions.

The complexity above counts ciphertext-level operations. The actual execution time of each operation depends on the ring dimension, ciphertext modulus and implementation. Rotations are generally more expensive than additions due to key switching.

Neither approach requires multiplication or rescaling, although additions and rotations introduce or propagate approximation errors.

### Packed dot products

For a ciphertext $c$ encrypting a vector $\mathbf z$ and a public weight vector $\mathbf w$, a packed dot product can be computed using SIMD multiplication followed by slot summation.

First, compute

$$
h_0=\operatorname{MulPlain}
\bigl(c,\operatorname{Encode}_{\Delta_w}(\mathbf w)\bigr),
$$

which encrypts the elementwise product $\mathbf z\odot\mathbf w$.

Applying the logarithmic slot summation algorithm to $h_0$ produces a ciphertext in which each slot approximates the dot product

$$
\mathbf z^\top\mathbf w
=\sum_{i=0}^{S-1}z_iw_i.
$$

Shorter vectors can be zero-padded. The scale of the product must be managed appropriately. Ciphertext-plaintext multiplication does not require relinearization.

## Advanced homomorphic operations

Polynomial approximation extends CKKS to nonpolynomial functions. For example, a polynomial can approximate a sigmoid over a bounded interval. Approximate comparison can be implemented by evaluating a polynomial approximation to the sign of the difference between two values. The comparison is less reliable when the values are close together.

One approach computes ranks by comparing all pairs of values on packed CKKS ciphertexts. It then uses those ranks to extract order statistics such as the median and to sort the encrypted values. It achieves a comparison depth of at most two, independent of the input length [@mazzone2025]. Earlier sorting methods have depths that grow with the input length $n$, with $O(k\log_k^2 n)$ for a $k$-way CKKS sorting network [@hong2021] and $O(\log_2^2 n)$ for bitonic sorting with CKKS-to-FHEW scheme switching [@lu2021pegasus].

## Example: encrypted linear-model inference

A linear score followed by a sigmoid is

$$
t=\mathbf w^\top\mathbf z+\beta,\qquad
\operatorname{sigmoid}(t)=\frac{1}{1+e^{-t}}.
$$

The linear score uses packed products, rotations, and additions. The sigmoid is usually replaced by a polynomial $p_d$ on a chosen bounded interval. For example, an odd cubic plus a constant has the form

$$
p_3(t)=a_0+a_1t+a_3t^3.
$$

Coefficients must be selected for the intended interval and approximation criterion. If

$$
\sup_{|t|\leq M}|p_d(t)-\operatorname{sigmoid}(t)|\leq\epsilon_{\mathrm{poly}},
$$

and CKKS evaluation returns $\widetilde y$ with $|\widetilde y-p_d(t)|\leq\epsilon_{\mathrm{HE}}$, then

$$
|\widetilde y-\operatorname{sigmoid}(t)|
\leq\epsilon_{\mathrm{poly}}+\epsilon_{\mathrm{HE}}.
$$

The second term includes input encoding, encryption, intermediate arithmetic, and scale-management error relative to the intended polynomial computation. Increasing polynomial degree can reduce approximation error while increasing multiplicative depth and CKKS error. The OpenFHE examples illustrate packed arithmetic, rotations, and polynomial evaluation [@openfheexamples].

## Leveled evaluation and bootstrapping

A leveled parameter set supplies enough modulus for a planned arithmetic circuit. Repeated rescaling consumes the modulus chain. Multiplicative depth, intermediate magnitudes, desired output precision, and evaluation-key costs determine how much headroom is needed.

Bootstrapping refreshes a low-level ciphertext so further evaluation is possible. Approximate CKKS bootstrapping includes linear transforms between coefficient and slot representations and an approximate modular-reduction step. It introduces its own error and computational cost; it does not recover digits already lost. This extends the leveled scheme toward fully homomorphic evaluation [@cheon2018bootstrapping].

## Correctness and confidentiality

For a target absolute error $\epsilon$, a numerical goal is

$$
\Pr[\|\widetilde{f(\mathbf z)}-f(\mathbf z)\|_\infty\leq\epsilon]
\geq1-\delta_{\mathrm{fail}}.
$$

This bounds computation error. IND-CPA instead bounds an adversary's distinguishing advantage when it sees ciphertexts and public material. Releasing decoded results exposes another interface: if $y$ is known and $\widetilde y=y+\eta$ is disclosed, then $\eta=\widetilde y-y$ becomes observable.

The [IND-CPA-D note](ind-cpa-d.md) explains that additional security question. The original CKKS paper [@cheon2017] gives construction and error analyses; it should not be treated as a standalone, complete worked IND-CPA-to-RLWE reduction for every modern CKKS implementation.

## References
