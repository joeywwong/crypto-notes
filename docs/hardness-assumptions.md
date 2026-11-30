# Hardness Assumptions

## 1. Lattice-Based Cryptography

Lattice-based cryptography is compelling for the following reasons:

**Post-quantum security.** Many lattice-based problems are conjectured to be computationally hard for both classical and quantum adversaries. Lattice-based constructions form an important part of NIST's post-quantum cryptographic standards [@nistpqc].

**Advanced cryptographic schemes.** The rich algebraic structure of lattices enables the construction of advanced cryptographic schemes, including fully homomorphic encryption (FHE) [@brakerski2012leveled; @brakerski2012gapsvp; @fan2012], homomorphic signatures [@gorbunov2015], and functional encryption [@boyen2013].

**Security based on worst-case hardness.** Cryptographic constructions typically rely on the average-case hardness of computational problems. An important property of lattice-based cryptography is the existence of worst-case to average-case reductions. Several results [@regev2005; @regev2009; @brakerski2013; @micciancio2007; @lyubashevsky2010; @lyubashevsky2013rings; @langlois2015] show that problems such as Learning with Errors (LWE), Short Integer Solution (SIS), and their ring and module variants are hard on average under appropriate worst-case lattice hardness assumptions.

In particular, an efficient algorithm for solving certain average-case instances of these problems would imply an efficient algorithm for solving corresponding worst-case lattice problems, such as approximate GapSVP or SIVP, subject to the conditions of the underlying reductions.

## 2. Learning with Errors (LWE) Problem

The Learning with Errors (LWE) problem, introduced by Regev [-@regev2005; -@regev2009], is a fundamental problem in modern lattice-based cryptography. Its hardness is related to the worst-case hardness of standard lattice problems, including the Gap Shortest Vector Problem (GapSVP) and the Shortest Independent Vectors Problem (SIVP) [@regev2005; @regev2009; @peikert2009].

### Definition 1 (LWE Distribution)

Let $n\geq 1$ be the dimension, $q\geq 2$ be a modulus, and $\chi$ be an error distribution over $\mathbb Z_q$.

For a secret vector

$$
\mathbf{s}\in\mathbb Z_q^n,
$$

the LWE distribution $A_{\mathbf{s},\chi}$ over

$$
\mathbb Z_q^n\times\mathbb Z_q
$$

is sampled by choosing a vector

$$
\mathbf a\overset{\$}{\leftarrow}\mathbb Z_q^n
$$

uniformly at random, sampling an error

$$
e\leftarrow\chi,
$$

and outputting the pair

$$
(\mathbf a,b)
=
(\mathbf a,\langle\mathbf a,\mathbf s\rangle+e)
\in\mathbb Z_q^n\times\mathbb Z_q,
$$

where

$$
b=\sum_{i=1}^{n}a_is_i+e\pmod q.
$$

The LWE problem has two primary forms: the search version and the decisional version. The search problem aims to recover the secret vector, whereas the decisional problem aims to distinguish LWE samples from uniformly random samples.

Both problems are parameterized by the number of samples $m$. For search LWE, sufficiently many informative samples are required to recover the secret with high probability.

### Definition 2 (Search LWE Problem)

Given $m$ samples

$$
(\mathbf a_i,b_i)\in
\mathbb Z_q^n\times\mathbb Z_q
$$

drawn independently from $A_{\mathbf s,\chi}$ for a uniformly random secret

$$
\mathbf s\in\mathbb Z_q^n
$$

fixed across all samples, the goal of the search LWE problem, denoted by

$$
\text{Search-LWE}_{n,q,\chi,m},
$$

is to recover $\mathbf s$.

### Definition 3 (Decisional LWE Problem)

Given $m$ samples

$$
(\mathbf a_i,b_i)\in
\mathbb Z_q^n\times\mathbb Z_q,
$$

drawn according to either of the following distributions:

1. The LWE distribution $A_{\mathbf s,\chi}$, for a uniformly random secret $\mathbf s\in\mathbb Z_q^n$ fixed across all samples.
2. The uniform distribution over $\mathbb Z_q^n\times\mathbb Z_q$.

The goal of the decisional LWE problem, denoted by

$$
\text{Decision-LWE}_{n,q,\chi,m},
$$

is to distinguish between these two cases with non-negligible advantage.

The decisional LWE hardness assumption states that, for appropriately chosen parameters, no probabilistic polynomial-time adversary can distinguish these distributions with non-negligible advantage.

## 3. Ring Learning with Errors (RLWE) Problem

The Ring Learning with Errors (RLWE) problem, introduced by Lyubashevsky, Peikert, and Regev [-@lyubashevsky2010; -@lyubashevsky2013rings], is an algebraic variant of LWE that provides significant efficiency improvements.

Instead of operating on vectors of integers, RLWE operates over algebraic rings, commonly represented as polynomial quotient rings. This structure enables more compact cryptographic representations and efficient polynomial arithmetic.

The security of several homomorphic encryption schemes, including the CKKS scheme [@cheon2017], relies on the hardness of RLWE.

### Definition 4 (Cyclotomic Ring)

Let $\Phi_M(X)$ be the $M$-th cyclotomic polynomial of degree

$$
N=\varphi(M),
$$

where $\varphi$ denotes Euler's totient function.

Let

$$
\mathcal R=\mathbb Z[X]/(\Phi_M(X))
$$

be the corresponding ring of integers, and let

$$
\mathcal R_q=\mathcal R/q\mathcal R
$$

denote the residue ring of $\mathcal R$ modulo an integer $q$.

In the power-of-two cyclotomic ring commonly used in CKKS, $M=2N$, where $N$ is a power of two. In this case,

$$
\Phi_M(X)=X^N+1,
$$

and therefore

$$
\boxed{
\mathcal R=\mathbb Z[X]/(X^N+1)
}
$$

and

$$
\mathcal R_q
=
\mathbb Z_q[X]/(X^N+1).
$$

For an integer polynomial $a\in\mathcal R$, the canonical embedding $CE(a)$ is defined as

$$
CE(a)
=
\left(a(\zeta_M^j)\right)_{j\in\mathbb Z_M^\times}
\in\mathbb C^N,
$$

where

$$
\zeta_M=e^{2\pi i/M}
$$

is a primitive $M$-th root of unity, and

$$
\mathbb Z_M^\times
=
\{j\in\mathbb Z_M:\gcd(j,M)=1\}.
$$

The canonical embedding is used to analyze the geometry of ideal lattices and the error distributions in RLWE [@lyubashevsky2013toolkit].

### Definition 5 (Gaussian Distribution)

For a positive real parameter $r$, the Gaussian function is defined as

$$
\rho_r(\mathbf z)
=
\exp\left(
-\frac{\pi\|\mathbf z\|^2}{r^2}
\right),
$$

where $\|\mathbf z\|$ denotes the Euclidean norm of the vector $\mathbf z$.

The discrete Gaussian distribution over a lattice $\Lambda$, denoted by $D_{\Lambda,r}$, assigns probability

$$
D_{\Lambda,r}(\mathbf z)
=
\frac{\rho_r(\mathbf z)}
{\rho_r(\Lambda)}
$$

to each $\mathbf z\in\Lambda$, where

$$
\rho_r(\Lambda)
=
\sum_{\mathbf x\in\Lambda}
\rho_r(\mathbf x).
$$

Alternatively, a continuous Gaussian distribution $\Psi_{\mathbf r}$, parameterized by a vector of positive Gaussian parameters $\mathbf r$, may be discretized using a suitable rounding procedure:

$$
\left\lfloor
\Psi_{\mathbf r}
\right\rceil_\Lambda.
$$

A discretized continuous Gaussian and a discrete Gaussian are generally distinct distributions. The precise choice of error distribution depends on the RLWE formulation and cryptographic construction [@micciancio2007; @lyubashevsky2013toolkit].

### Definition 6 (RLWE Distribution)

Let

$$
K=\mathbb Q[X]/(\Phi_M(X))
$$

be the cyclotomic number field associated with $\mathcal R$.

The dual fractional ideal $\mathcal R^\vee$ is defined as

$$
\mathcal R^\vee
=
\left\{
x\in K:
\operatorname{Tr}_{K/\mathbb Q}(x\mathcal R)
\subseteq\mathbb Z
\right\},
$$

where $\operatorname{Tr}_{K/\mathbb Q}$ denotes the field trace.

For the power-of-two cyclotomic ring

$$
\mathcal R=\mathbb Z[X]/(X^N+1),
$$

the dual fractional ideal is given by

$$
\boxed{
\mathcal R^\vee=N^{-1}\cdot\mathcal R
}
$$

Define

$$
\mathcal R_q^\vee
=
\mathcal R^\vee/q\mathcal R^\vee.
$$

For a secret

$$
s\in\mathcal R_q^\vee,
$$

let $q\geq 2$ be the modulus,

$$
\mathbf r\in(\mathbb R_{>0})^N
$$

be a vector of Gaussian parameters, and

$$
\chi:=
\left\lfloor
\Psi_{\mathbf r}
\right\rceil_{\mathcal R^\vee}
$$

be an error distribution obtained by discretizing the Gaussian distribution in the canonical embedding onto $\mathcal R^\vee$.

A discretized RLWE distribution $A_{N,q,\chi}(s)$ over

$$
\mathcal R_q\times\mathcal R_q^\vee
$$

is sampled by choosing

$$
a\overset{\$}{\leftarrow}\mathcal R_q
$$

uniformly at random, sampling

$$
e\leftarrow\chi,
$$

and outputting an RLWE sample

$$
\boxed{
(a,a\cdot s+e)
\in
\mathcal R_q\times\mathcal R_q^\vee
}
$$

where the second component is taken modulo $q\mathcal R^\vee$.

### Dual and Non-Dual RLWE Formulations

An RLWE sample is also commonly represented as

$$
(a,a\cdot s+e)
\in\mathcal R_q\times\mathcal R_q.
$$

The dual formulation is particularly relevant to foundational hardness reductions involving error distributions defined in the canonical embedding [@lyubashevsky2010; @lyubashevsky2013rings; @lyubashevsky2013toolkit].

For a power-of-two cyclotomic ring, the dual fractional ideal satisfies

$$
\mathcal R^\vee=N^{-1}\cdot\mathcal R.
$$

Consequently, multiplication by a factor $t=N$ maps elements of $\mathcal R^\vee$ to $\mathcal R$.

Given an RLWE sample

$$
(a,a\cdot s+e)
\in\mathcal R_q\times\mathcal R_q^\vee,
$$

multiplying the second component by $t$ gives

$$
(a,t(a\cdot s+e))
=
(a,a\cdot ts+te).
$$

Since

$$
ts\in\mathcal R_q,\qquad te\in\mathcal R_q
$$

after applying the induced quotient-module isomorphism, the transformed sample satisfies

$$
(a,a\cdot ts+te)
\in\mathcal R_q\times\mathcal R_q.
$$

By defining

$$
s'=ts,\qquad e'=te,
$$

the RLWE sample can be expressed as

$$
\boxed{
(a,a\cdot s'+e')
\in\mathcal R_q\times\mathcal R_q
}
$$

The transformation preserves the algebraic form of the RLWE problem, provided that the secret and error distributions are transformed accordingly.

The non-dual representation is commonly used when describing the algorithms of practical homomorphic encryption schemes such as CKKS.

### Definition 7 (Search RLWE Problem)

Given a set of samples

$$
(a_i,b_i)\in
\mathcal R_q\times\mathcal R_q^\vee,
$$

where

$$
b_i=a_i\cdot s+e_i,
$$

drawn from the RLWE distribution $A_{N,q,\chi}(s)$ with a common secret $s$, the goal of the search RLWE problem is to recover $s$.

### Definition 8 (Decisional RLWE Problem)

Given a set of samples drawn according to either:

1. The RLWE distribution $A_{N,q,\chi}(s)$, with a uniformly random secret $s\in\mathcal R_q^\vee$ fixed across all samples.
2. The uniform distribution over $\mathcal R_q\times\mathcal R_q^\vee$.

The goal of the decisional RLWE problem is to distinguish between these two distributions with non-negligible advantage.

For appropriately chosen parameters and error distributions, RLWE hardness can be related to the worst-case hardness of computational problems on ideal lattices [@lyubashevsky2010; @lyubashevsky2013rings].

## 4. Module Learning with Errors (MLWE) Problem

The Module Learning with Errors (MLWE) problem, introduced by Langlois and Stehlé [-@langlois2015], generalizes the algebraic formulations of LWE and RLWE, providing a flexible trade-off between algebraic structure and computational efficiency.

Instead of operating on single polynomials in a ring $\mathcal R$, MLWE operates on modules over $\mathcal R$, represented as vectors of ring elements.

MLWE is the principal hardness problem underlying CRYSTALS-Kyber [@bos2018], standardized by NIST as ML-KEM (FIPS 203) [@nist2024mlkem]. It is also relevant to CRYSTALS-Dilithium [@ducas2018], standardized as ML-DSA (FIPS 204) [@nist2024mldsa], whose security additionally involves Module-SIS-related problems.

### Definition 9 (MLWE Distribution)

Let $\mathcal R_q$ be a polynomial quotient ring modulo $q$, for example,

$$
\mathcal R_q
=
\mathbb Z_q[X]/(X^d+1),
$$

where $d\geq 1$ is the degree of the defining polynomial.

Let $k\geq 1$ be the rank of the module and $\chi$ be an error distribution over $\mathcal R_q$.

For a secret vector

$$
\mathbf s\in\mathcal R_q^k,
$$

the MLWE distribution $A_{\mathbf s,\chi}$ is sampled by choosing a vector

$$
\mathbf a\overset{\$}{\leftarrow}\mathcal R_q^k
$$

uniformly at random, sampling an error

$$
e\leftarrow\chi,
$$

and outputting the pair

$$
\boxed{
(\mathbf a,b)
=
(\mathbf a,\langle\mathbf a,\mathbf s\rangle+e)
\in\mathcal R_q^k\times\mathcal R_q
}
$$

where

$$
\begin{aligned}
b
&=\langle\mathbf a,\mathbf s\rangle+e\\
&=\sum_{i=1}^{k}a_i\cdot s_i+e.
\end{aligned}
$$

Here, multiplication and addition are performed in the ring $\mathcal R_q$.

Using $\mathbb Z_q$ as $\mathcal R_q$ in the MLWE definition yields the ordinary LWE formulation. On the other hand, setting $k=1$ yields the non-dual RLWE formulation, with compatible secret and error distributions.

### Definition 10 (Search MLWE Problem)

Given a set of samples

$$
(\mathbf a_i,b_i)
\in\mathcal R_q^k\times\mathcal R_q,
$$

where

$$
b_i=\langle\mathbf a_i,\mathbf s\rangle+e_i,
$$

drawn from the MLWE distribution $A_{\mathbf s,\chi}$ with a common secret $\mathbf s$, the goal of the search MLWE problem is to recover the secret vector

$$
\mathbf s\in\mathcal R_q^k.
$$

### Definition 11 (Decisional MLWE Problem)

Given a set of samples drawn according to either:

1. The MLWE distribution $A_{\mathbf s,\chi}$, with a uniformly random secret $\mathbf s\in\mathcal R_q^k$ fixed across all samples.
2. The uniform distribution over $\mathcal R_q^k\times\mathcal R_q$.

The goal of the decisional MLWE problem is to distinguish between these two distributions with non-negligible advantage.

For appropriately chosen parameters, MLWE hardness can be related to the worst-case hardness of computational problems on module lattices [@langlois2015].

### Relationship between LWE, RLWE and MLWE

The algebraic relationship between the three problems can be summarized as follows.

| Property | LWE | RLWE | MLWE |
|--------|--------|--------|--------|
| Secret space | $\mathbb Z_q^n$ | $\mathcal R_q$ | $\mathcal R_q^k$ |
| Sample space | $\mathbb Z_q^n\times\mathbb Z_q$ | $\mathcal R_q\times\mathcal R_q$ | $\mathcal R_q^k\times\mathcal R_q$ |
| Sample equation | $b=\langle\mathbf a,\mathbf s\rangle+e$ | $b=as+e$ | $b=\langle\mathbf a,\mathbf s\rangle+e$ |
| Underlying lattice family in hardness reductions | General lattices | Ideal lattices | Module lattices |
| Secret coefficient dimension | $n$ | $N$ | $kN$ |
| Example construction | FrodoKEM | CKKS | ML-KEM |

Here, $N$ denotes the degree of the polynomial defining the ring, and $k$ denotes the module rank.

The table uses the non-dual formulations of RLWE and MLWE. Although MLWE generalizes the algebraic formulations of LWE and RLWE, this relationship does not establish an unconditional ranking of their concrete security.

## Short Integer Solution (SIS)

## Ring Short Integer Solution (Ring-SIS)

## Module Short Integer Solution (Module-SIS)

## Gap Shortest Vector Problem (GapSVP)

## Shortest Independent Vectors Problem (SIVP)

## References
