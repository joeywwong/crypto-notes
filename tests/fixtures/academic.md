# Academic publishing fixture

[Home](index.md)

## Equations

See \eqref{eq:sum} and \ref{eq:gather}, or use math delimiters as in $\eqref{eq:sum}$.

\begin{equation}
\label{eq:sum}
\begin{aligned}
  1+2 &= 3, \\
  3+4 &= 7.
\end{aligned}
\end{equation}

\begin{equation*}
1+1=2.
\end{equation*}

\begin{align}
  2+2 &= 4 \label{eq:align} \\
  2+3 &= 5 \notag
\end{align}

\begin{gather}
  2^2=4 \label{eq:gather} \\
  3^2=9
\end{gather}

$$
4+4=8.
$$

## Citations

Single citations [@regev2005] and @cheon2017, and grouped
[@lyubashevsky2010; @regev2005]. See also [@regev2005, pp. 84–85].

Same authors and year [@lyubashevsky2013toolkit; @lyubashevsky2013rings].
Additional entry types [@bonehshoup2023; @fan2012; @nist2024mlkem].

## Statements

See [[def:even]], [[thm:sum]], [[lem:zero]], [[cor:double]], [[prop:opposite]],
[[rem:notation]], [[ex:negatives]], and the [[proof:sum]].

/// definition | Even integer
    label: def:even

An integer $n$ is even if $n=2k$ for an integer $k$.
///

/// theorem | Closure under addition
    label: thm:sum

The sum of two even integers is even.
///

/// proof
    label: proof:sum

Write $x=2a$ and $y=2b$. Then $x+y=2(a+b)$.
///

/// lemma
    label: lem:zero

Zero is even.
///

/// corollary
    label: cor:double

Twice an even integer is even.
///

/// proposition
    label: prop:opposite

The negative of an even integer is even.
///

/// remark
    label: rem:notation

The definition also applies to negative integers.
///

/// example
    label: ex:negatives

The integer $-4$ is even.
///

/// theorem

The sum of three even integers is even.
///

## Figures and tables

See [[fig:add]], [[fig:double]] and [[tab:examples]], followed by [[tab:more]].

/// figure | Adding two.
    label: fig:add

**Input** $n$ → **Add two** $n+2$ → **Output**
///

/// figure | An unnumbered diagram.
    numbered: false

**Input** $n$ → **Output** $n$
///

/// figure | Doubling.
    label: fig:double

**Input** $n$ → **Output** $2n$
///

/// table | Examples of adding two.
    label: tab:examples

| Input value | Operation applied to the input | Intermediate expression | Final output | Result classification |
| ---: | :--- | :--- | ---: | :--- |
| $2$ | Add two to the input value | $2+2$ | $4$ | Even integer |
| $8$ | Add two to the input value | $8+2$ | $10$ | Even integer |
///

/// table | An unnumbered table.
    numbered: false

| Input | Output |
| ---: | ---: |
| $2$ | $2$ |
///

/// table | One more example.
    label: tab:more

| Input | Output |
| ---: | ---: |
| $4$ | $6$ |
///
