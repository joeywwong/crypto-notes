---
description: Bilinear maps, hidden products, source and target groups, and their role in Groth16 verification.
---

# Pairings and bilinear maps

A cryptographic pairing lets a verifier check multiplicative relations between scalars represented by group elements. Its central identity is

$$
e([a]P,[b]Q)=e(P,Q)^{ab}.
$$

The inputs represent scalars $a$ and $b$ whose recovery is assumed hard for suitable distributions and groups. The output represents their product in a different group. This ability to check products is the algebraic ingredient used in [Groth16](groth16.md).

## The three groups

Let $\mathbb G_1$ and $\mathbb G_2$ be cyclic groups of the same prime order $r$, written additively. Let $P$ and $Q$ be generators. Let $\mathbb G_T$ be a cyclic group of order $r$, written multiplicatively. A pairing is a map

$$
e:\mathbb G_1\times\mathbb G_2\longrightarrow\mathbb G_T.
$$

| Symbol | Meaning |
| --- | --- |
| $a,b\in\mathbb F_r$ | Scalars; arithmetic is modulo $r$ |
| $[a]P\in\mathbb G_1$ | Scalar multiplication of the point $P$ |
| $[b]Q\in\mathbb G_2$ | Scalar multiplication of the point $Q$ |
| $g_T=e(P,Q)$ | A generator of the target group |
| $g_T^{ab}\in\mathbb G_T$ | The product $ab$ represented as an exponent |

The bracket notation $[a]P$ means repeated group addition, extended modulo $r$. It is not multiplication of a point's coordinates.

In elliptic-curve constructions, the source groups are suitable prime-order subgroups associated with an elliptic curve; the target lies in the multiplicative group of an extension field. The curve's coordinate-field characteristic and the subgroup order $r$ are different parameters. A Groth16 circuit uses the scalar field $\mathbb F_r$.

## The required properties

**Bilinearity** means linearity in each input separately:

$$
\begin{aligned}
e(X+X',Y)&=e(X,Y)e(X',Y),\\
e(X,Y+Y')&=e(X,Y)e(X,Y').
\end{aligned}
$$

Consequently, for scalars $a,b$,

$$
e([a]X,[b]Y)=e(X,Y)^{ab}.
$$

**Non-degeneracy** rules out a useless map that always returns the identity. For generators in these prime-order groups, $e(P,Q)\ne 1_T$, so $e(P,Q)$ has order $r$.

**Efficient computability** means that an algorithm can evaluate $e(X,Y)$ from the public group elements. It does not need their discrete logarithms. The mathematical properties and the available maps between source groups must be considered together when selecting a pairing. [Galbraith, Paterson, and Smart, *Pairings for Cryptographers*](https://eprint.iacr.org/2006/165).

## From additions to a hidden product

If $A=[a]P$ and $B=[b]P$, ordinary group operations give

$$
A+B=[a+b]P,\qquad [c]A=[ca]P
$$

for a **known** scalar $c$. They do not generally let someone compute $[ab]P$ from $A$ and $B$.

With a pairing, if the second scalar is represented in $\mathbb G_2$, the verifier can compute

$$
e([a]P,[b]Q)=g_T^{ab}.
$$

This output is in $\mathbb G_T$. There is no general efficient operation taking it back to $[ab]P$. Nor can it be fed into the first input of the same pairing: the types do not match. A bilinear pairing therefore does not provide an arbitrary chain of hidden multiplications.

### Checking one multiplication

Suppose someone supplies $A=[a]P$, $B=[b]Q$, and $C=[c]P$. Check

$$
e(A,B)\stackrel{?}{=}e(C,Q).
$$

Since $g_T$ has order $r$, this is equivalent to $ab=c\pmod r$.

For a small algebraic example, take $r=101$, $a=7$, and $b=9$. The two sides agree for $c=63$ and disagree for $c=64$. This is arithmetic illustrating the equation, not a secure curve or an implementation of a pairing.

### Pairing products and inner products

Let $X_i=[a_i]P$ and $Y_i=[b_i]Q$. Repeated bilinearity gives

$$
\prod_{i=1}^{n}e(X_i,Y_i)
=g_T^{\sum_{i=1}^{n}a_i b_i}.
$$

Since $g_T$ has order $r$, this yields the equivalence

$$
\prod_{i=1}^{n}e(X_i,Y_i)=1_T
\quad\Longleftrightarrow\quad
\langle\mathbf a,\mathbf b\rangle=0\pmod r.
$$

Negative terms can be represented by negating a source-group point, because $e(-X,Y)=e(X,Y)^{-1}$. This is the algebra behind pairing-product verification interfaces.

A product of matched pairings must be distinguished from pairing two sums:

$$
e\!\left(\sum_iX_i,\sum_jY_j\right)
=g_T^{\sum_i\sum_j a_i b_j}.
$$

The latter includes cross terms. Combining Miller loops for a product does not replace the intended equation with a pairing of aggregated points.

!!! note "An equation is not a proof of knowledge"

    This check establishes a relation among the supplied group elements. By itself it does not establish that the supplier knows their discrete logarithms, that they encode a complete circuit witness, or that the encoding hides every property of a secret. Groth16 needs a structured reference string and a full security argument as well.

## Symmetric and asymmetric pairings

| Type | Source-group relationship |
| --- | --- |
| Type 1 | The two source groups are the same |
| Type 2 | Distinct source groups with an efficient homomorphism from $\mathbb G_2$ to $\mathbb G_1$ |
| Type 3 | Distinct source groups with no known efficient homomorphism in either direction |

These are computational distinctions; abstract cyclic groups of the same order are isomorphic. In the asymmetric setting, an element of $\mathbb G_1$ cannot simply be used where an element of $\mathbb G_2$ is required. The pairing taxonomy is developed in [*Pairings for Cryptographers*](https://eprint.iacr.org/2006/165).

Also distinguish **discrete-logarithm hardness** from **decisional Diffie–Hellman hardness**. For a symmetric pairing, a proposed tuple $(P,[a]P,[b]P,[c]P)$ can be tested for $c=ab$ by pairing, even when recovering $a$ remains hard. One computational problem becoming easy does not make all discrete logarithms easy.

Explicitly, the symmetric test is

$$
e([a]P,[b]P)\stackrel{?}{=}e(P,[c]P).
$$

In a Type 3 setting, $e([a]P,[b]P)$ is not even a well-typed expression: the second point belongs to the wrong source group. Having a pairing therefore does not automatically give this same-source DDH test.

## Where Groth16 uses the pairing

Groth16 supplies $A,C\in\mathbb G_1$ and $B\in\mathbb G_2$. Its verifier checks an equation of the form

$$
e(A,B)=e(\alpha_1,\beta_2)\,
e(\mathrm{vk}_x,\gamma_2)\,
e(C,\delta_2),
$$

where the Greek-letter points come from the verification key and $\mathrm{vk}_x$ is a linear combination determined by the public inputs. The left side checks a product; the right side combines the setup, public input, and proof contributions. [Groth, §3.2](https://discovery.ucl.ac.uk/id/eprint/1501201/1/Groth_SNARK9.pdf).

The [Groth16 note](groth16.md) derives how this fits the circuit's polynomial identity and why bilinearity alone does not establish soundness or zero knowledge.

## Computing a pairing product

Pairing implementations typically use a **Miller loop** followed by a **final exponentiation**. To test a product of pairings, an implementation can combine the Miller-loop contributions and perform one final exponentiation. An intermediate Miller-loop value should not be treated as the final target-group pairing value. The [arkworks verifier](https://docs.rs/ark-groth16/0.6.0/src/ark_groth16/verifier.rs.html) uses this structure.

For a curve over $\mathbb F_p$ with subgroup order $r\ne p$, the embedding degree is the smallest $k$ such that $r\mid p^k-1$. The target can be represented as

$$
\mathbb G_T=\mu_r
=\{z\in\mathbb F_{p^k}^{\times}:z^r=1\}.
$$

For reduced Tate/ate-style pairings, the final exponentiation has the form

$$
e(X,Y)=f_{X,Y}^{(p^k-1)/r},
$$

where $f_{X,Y}$ is the relevant nonzero Miller-loop result in the extension field. The exponent places the result in the order-$r$ subgroup. Security must consider discrete logarithms in the source groups and this target field. See [*Pairings for Cryptographers*](https://eprint.iacr.org/2006/165) for the construction choices behind this abstract interface.

Actual verification also depends on valid encodings, the correct curve and subgroup, and the protocol's treatment of identity points. These conditions are part of the concrete verification interface; [EIP-197](https://eips.ethereum.org/EIPS/eip-197), for example, specifies input validation for its pairing check.

## Further reading

- [Galbraith, Paterson, and Smart — *Pairings for Cryptographers*](https://eprint.iacr.org/2006/165): properties and source-group choices.
- [Groth — *On the Size of Pairing-based Non-interactive Arguments*](https://eprint.iacr.org/2016/260): the construction behind Groth16, especially §3.2.
- [Security definitions and reductions](../foundations/security.md): what an algebraic verification identity does and does not prove.
