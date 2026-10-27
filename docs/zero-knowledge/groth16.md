---
description: Arithmetic constraints, QAPs, the Groth16 verification equation, and the role of bilinear pairings.
---

# Groth16

Groth16 is a preprocessing zero-knowledge succinct non-interactive argument of knowledge for arithmetic-circuit satisfiability. Given public inputs $x$, a prover demonstrates knowledge of a private witness $w$ satisfying a relation $R(x,w)=1$. The proof contains two elements of $\mathbb G_1$ and one of $\mathbb G_2$. [Groth, EUROCRYPT 2016](https://eprint.iacr.org/2016/260).

This note uses the additive source-group notation from [Pairings and bilinear maps](pairings.md). All circuit arithmetic is over the scalar field $\mathbb F_r$.

## From a computation to constraints

A rank-1 constraint system (R1CS) expresses each constraint as

$$
\langle \mathbf a_j,\mathbf z\rangle
\langle \mathbf b_j,\mathbf z\rangle
=\langle \mathbf c_j,\mathbf z\rangle,
$$

where $\mathbf z=(1,x_1,\ldots,x_\ell,w_1,\ldots)$ includes a constant coordinate, public inputs, and private witness values.

For example, a relation $w^2=x$ can use $\mathbf z=(1,x,w)$ and the constraint

$$
\langle(0,0,1),\mathbf z\rangle^2
=\langle(0,1,0),\mathbf z\rangle.
$$

This means equality in $\mathbb F_r$. A relation intended to describe bounded integers also needs range constraints; field arithmetic alone does not enforce an integer interpretation.

### A credential predicate as arithmetic constraints

A basic private-attribute statement can use public input $x=(pk_I,C,T)$ and witness $w=(\mathrm{attrs},\mathrm{sig},\rho)$, with relation

$$
\begin{aligned}
R(x,w)={}&
\bigl[\operatorname{VerifySig}_{pk_I}(\mathrm{attrs},\mathrm{sig})=1\bigr]\\
&\land\bigl[C=\operatorname{Commit}(\mathrm{attrs};\rho)\bigr]\\
&\land\bigl[\mathrm{attrs.age}\geq T\bigr].
\end{aligned}
$$

The signature authenticates the attribute encoding; the commitment binds the public statement to the same hidden attributes. The circuit must implement the chosen signature, commitment, and predicate. Holder binding, revocation, and replay prevention require their own constraints when part of the intended statement.

For an unsigned $k$-bit attribute $a$ and public $0\leq T<2^k$, the inequality can be implemented with a $k$-bit difference $d$:

$$
\begin{aligned}
a&=\sum_{j=0}^{k-1}2^j a_j,& a_j(a_j-1)&=0,\\
d&=\sum_{j=0}^{k-1}2^j d_j,& d_j(d_j-1)&=0,\\
a&=T+d.
\end{aligned}
$$

If $r>2^{k+1}$, these bounds prevent modular wraparound in $T+d$, so the field constraints enforce the intended integer inequality. A bare equation $a-T=d$ without bounded decompositions would not do so.

## From constraints to a polynomial identity

Interpolate the constraint coefficients at distinct field points $t_1,\ldots,t_n$ to obtain polynomials $u_i(X),v_i(X),w_i(X)$. For the assignment $\mathbf z$, set

$$
U(X)=\sum_i z_i u_i(X),\quad
V(X)=\sum_i z_i v_i(X),\quad
W(X)=\sum_i z_i w_i(X).
$$

The constraints hold precisely when $U(t_j)V(t_j)-W(t_j)=0$ for each $j$. With

$$
T(X)=\prod_{j=1}^{n}(X-t_j),
$$

this is equivalent to the existence of a quotient polynomial $H$ such that

$$
U(X)V(X)-W(X)=H(X)T(X).
$$

This is a **quadratic arithmetic program** (QAP). Interpolation is what makes the equivalence work: each constraint becomes a root of the same polynomial. The [arkworks R1CS-to-QAP implementation](https://docs.rs/ark-groth16/0.6.0/ark_groth16/r1cs_to_qap/index.html) performs this reduction.

More explicitly, the Lagrange basis for the distinct constraint points is

$$
\ell_j(X)=\prod_{h\ne j}\frac{X-t_h}{t_j-t_h},
\qquad \ell_j(t_h)=\begin{cases}1&j=h,\\0&j\ne h.\end{cases}
$$

Taking $u_i(X)=\sum_j a_{j,i}\ell_j(X)$, and similarly for $v_i,w_i$, gives $U(t_j)=\langle\mathbf a_j,\mathbf z\rangle$. Thus the R1CS equations are exactly the evaluations of $UV-W$ at the $t_j$. The degree bounds are

$$
\deg U,\deg V,\deg W\leq n-1,
\qquad \deg H\leq n-2\quad(n\geq2).
$$

## Setup and proving

Setup produces a proving key and a verification key for the relation. These contain structured group encodings of polynomial evaluations at a secret point $\tau$, together with additional setup scalars. They let a prover form required linear combinations without learning $\tau$.

The prover uses a satisfying assignment and fresh randomness to create

$$
\pi=(A,B,C)\in\mathbb G_1\times\mathbb G_2\times\mathbb G_1.
$$

The fresh randomness provides witness hiding as part of the construction. Hard-to-invert scalar multiplication alone is not a zero-knowledge argument: deterministic encodings can reveal equality or permit guesses about a small secret domain.

The reference string is public; the setup trapdoor must remain unknown. Retaining sufficient trapdoor information can enable forged proofs. Standard Groth16 preprocessing is specific to the relation, so changing the circuit requires corresponding setup material. See the [original construction, §3.2](https://discovery.ucl.ac.uk/id/eprint/1501201/1/Groth_SNARK9.pdf).

## The verification equation

Write the verification-key elements as

$$
\alpha_1\in\mathbb G_1,\qquad
\beta_2,\gamma_2,\delta_2\in\mathbb G_2,
$$

with public-input basis points $\mathrm{IC}_0,\ldots,\mathrm{IC}_\ell\in\mathbb G_1$. The verifier computes

$$
\mathrm{vk}_x=\mathrm{IC}_0+\sum_{i=1}^{\ell}[x_i]\mathrm{IC}_i
$$

and checks

$$
e(A,B)\stackrel{?}{=}
e(\alpha_1,\beta_2)\,
e(\mathrm{vk}_x,\gamma_2)\,
e(C,\delta_2).
$$

To see its algebraic form, write $A=[a]P$, $B=[b]Q$, $C=[c]P$, and $\mathrm{vk}_x=[k_x]P$. Bilinearity turns this into the scalar relation

$$
ab=\alpha\beta+k_x\gamma+c\delta\pmod r.
$$

The verifier never needs to recover these scalars. The proving key is structured so that a valid QAP witness produces this equality.

### Connecting the equation to the QAP

For a direct algebraic check, abbreviate the evaluations as

$$
U=U(\tau),\qquad V=V(\tau),\qquad W=W(\tau).
$$

Define

$$
L_i=\beta u_i(\tau)+\alpha v_i(\tau)+w_i(\tau).
$$

Separate the constant and public-input coordinates from the private coordinates:

$$
L_{\mathrm{pub}}=\sum_{i\,\mathrm{public}}z_iL_i,\qquad
L_{\mathrm{priv}}=\sum_{i\,\mathrm{private}}z_iL_i.
$$

Here the public sum includes $z_0=1$, and $k_x=L_{\mathrm{pub}}/\gamma$. With independent blinding scalars $\rho,\sigma$, the proof exponents have the form

$$
\begin{aligned}
a&=\alpha+U+\rho\delta,\\
b&=\beta+V+\sigma\delta,\\
c&=\frac{L_{\mathrm{priv}}+H(\tau)T(\tau)}{\delta}\\
 &\quad+\sigma(\alpha+U)+\rho(\beta+V)+\rho\sigma\delta.
\end{aligned}
$$

The setup chooses nonzero $\gamma,\delta$. Expanding these expressions gives

$$
ab-\alpha\beta-k_x\gamma-c\delta
=UV-W-H(\tau)T(\tau)=0.
$$

The last equality follows from the QAP identity. This calculation explains **completeness**. It is a description of hidden exponents, not instructions for recovering the trapdoor from the public key. Establishing knowledge soundness against an adversarial prover requires the separate security argument. [Construction in §3.2](https://discovery.ucl.ac.uk/id/eprint/1501201/1/Groth_SNARK9.pdf).

### Why descriptions say either three or four pairings

The displayed equation contains four pairing terms. However, $e(\alpha_1,\beta_2)$ depends only on the verification key and can be precomputed. The online check then combines three input-dependent terms:

$$
e(A,B)\,e(-\mathrm{vk}_x,\gamma_2)\,e(-C,\delta_2)
\stackrel{?}{=}e(\alpha_1,\beta_2).
$$

The [arkworks verifier](https://docs.rs/ark-groth16/0.6.0/src/ark_groth16/verifier.rs.html) precomputes the fixed term and uses a multi-Miller loop followed by final exponentiation. A product-check interface can instead express all four terms as a product equal to $1_T$.

Proof size is constant in group elements. Verification still includes a linear combination over the public inputs, so “constant-size proof” does not imply that all verification work is independent of input length.

## The security claims have different jobs

| Property | Question |
| --- | --- |
| Completeness | Does a valid witness produce an accepting proof? |
| Knowledge soundness | Can an accepting prover be associated with an extractable witness under the security model? |
| Zero knowledge | Can the proof be simulated from the public statement without the witness? |

The original paper analyzes knowledge soundness in the generic bilinear group model. It should not be described as following merely from discrete-logarithm hardness. [Groth, Theorem 3](https://discovery.ucl.ac.uk/id/eprint/1501201/1/Groth_SNARK9.pdf).

For a valid pair $(x,w)$, completeness requires

$$
\Pr\!\left[
\operatorname{Verify}(\mathrm{vk},x,
\operatorname{Prove}(\mathrm{pk},x,w))=1
\right]=1,
$$

over honest setup and prover randomness. A schematic knowledge-soundness statement instead bounds the event that verification accepts but an extractor fails to obtain a valid witness:

$$
\Pr\!\left[
\operatorname{Verify}(\mathrm{vk},x,\pi)=1
\land R(x,w_{\mathrm{ext}})=0
\right]\leq\operatorname{negl}(\lambda).
$$

Here $w_{\mathrm{ext}}=\mathcal E^{\mathcal A}(x)$ is understood within the specified extraction experiment; the extractor's access to the prover depends on the proof model. It is not an algorithm promised to every real-world verifier.

Zero knowledge compares the real proof distribution with simulation from the public statement and the simulator's setup trapdoor:

$$
(\mathrm{crs},x,\pi_{\mathrm{real}})
\approx_c
(\mathrm{crs},x,\operatorname{Sim}(\mathrm{td},x)).
$$

This is the usual distributional form; Groth's original construction establishes the stronger property of perfect zero knowledge in its stated model. Simulation does not take the real witness as input.

At the application boundary, the verified relation must bind the intended public inputs, parameters, and context. A proof of satisfiability only says what the encoded constraints say. See [Security definitions and reductions](../foundations/security.md) for the distinction between an equation, a model, and a security theorem.
