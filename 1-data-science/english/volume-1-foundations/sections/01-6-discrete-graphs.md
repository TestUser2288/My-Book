## 1.6 ➕ Going further: discrete mathematics and graphs

> 🧭 **Optional section.** Everything so far dealt with quantities that vary *continuously* (prices, times, slopes). Here we count and connect: distinct objects, choices, links. These tools are used in probability (chapter 2), algorithms (chapter 4), databases (chapter 5) and recommender systems.

### 1.6.1 Sets: the basic language

A **set** is a collection of distinct objects, in no particular order. The owner offers four products: $P = \{\text{bowl}, \text{rug}, \text{lamp}, \text{tray}\}$. This week's customers bought subsets of $P$.

The operations from the notation sheet (1.4.2) can be done by hand. Take two baskets: $A = \{\text{bowl}, \text{rug}, \text{lamp}\}$ and $B = \{\text{bowl}, \text{tray}\}$. Then

- the **union** $A\cup B = \{\text{bowl}, \text{rug}, \text{lamp}, \text{tray}\}$;
- the **intersection** $A\cap B = \{\text{bowl}\}$;
- the **difference** $A\setminus B = \{\text{rug}, \text{lamp}\}$;
- the **size** $|A| = 3$.


```python hide
basket_a = {"bowl", "rug", "lamp"}
basket_b = {"bowl", "tray"}

print("union        :", sorted(basket_a | basket_b))
print("intersection :", sorted(basket_a & basket_b))
print("A without B  :", sorted(basket_a - basket_b))
print("size         :", len(basket_a))
```
<!--output-->
```text
union        : ['bowl', 'lamp', 'rug', 'tray']
intersection : ['bowl']
A without B  : ['lamp', 'rug']
size         : 3
```

> 💡 **Jaccard similarity.** How do we measure how alike two baskets are? Divide the size of what they have **in common** by the size of what they have **in total**:
>
> $$J(A, B) = \frac{|A\cap B|}{|A\cup B|}.$$
>
> It is 1 if the baskets are identical, 0 if they have nothing in common. It is the set version of the cosine similarity from 1.1.1.

```python hide
def jaccard(a, b):
    return len(a & b) / len(a | b)

print("Jaccard(A, B) =", round(jaccard(basket_a, basket_b), 3))
```
<!--output-->
```text
Jaccard(A, B) = 0.25
```

One product in common (the bowl), out of four products in total: $1/4 = 0.25$.

### 1.6.2 Counting: the multiplication principle

> 💡 **Intuition.** If you have 3 sweaters and 4 pairs of pants, you have $3\times 4 = 12$ outfits. When independent choices follow one another, you **multiply** the number of options.

The owner wants to offer a **gift box**: a main product (4 choices), a wrapping (3 choices), a message card (2 choices). The number of different boxes is $4\times3\times2 = 24$.

**Permutations.** In how many ways can we **arrange** $n$ distinct objects in order? $n$ choices for the first place, $n-1$ for the next, and so on:

$$n! = n\times(n-1)\times\dots\times 2\times 1.$$

The 4 products can be lined up in the shop window in $4! = 24$ ways.

**Ordered and unordered selections.** Choosing $k$ objects out of $n$:

- *when order matters* (a podium: 1st, 2nd, 3rd): $\dfrac{n!}{(n-k)!}$;
- *when order does not matter* (a basket of 3 products):

$$\binom{n}{k} = \frac{n!}{k!\,(n-k)!}.$$

> 📐 **Why this formula?** There are $\frac{n!}{(n-k)!}$ ways to choose $k$ objects *in order*. But each group of $k$ objects has been counted $k!$ times (once for each possible order). So we divide by $k!$.

```python hide
import math
print("outfits              :", 3 * 4)
print("gift boxes           :", 4 * 3 * 2)
print("window orders        :", math.factorial(4))
print("baskets of 2 out of 4:", math.comb(4, 2))
print("podium of 3 out of 10:", math.perm(10, 3))
print("baskets of 3 out of 40:", math.comb(40, 3))
```
<!--output-->
```text
outfits              : 12
gift boxes           : 24
window orders        : 24
baskets of 2 out of 4: 6
podium of 3 out of 10: 720
baskets of 3 out of 40: 9880
```

A few values: $\binom{4}{2} = 6$; a podium of 3 out of 10 has $10\cdot9\cdot8 = 720$ possibilities; and $\binom{40}{3} = \dfrac{40\cdot39\cdot38}{3\cdot2\cdot1} = 9{,}880$.

> 🧪 **Beware of the explosion.** If the catalog has 40 products, there are already 9,880 baskets of three products. For baskets of ten products out of 40, we pass 847 million:

```python hide
print(math.comb(40, 10))
```
<!--output-->
```text
847660528
```

This is why recommendation algorithms cannot **enumerate** every case: we will come back to it with complexity (the ➕ section of chapter 4).

**Pascal's triangle and the binomial theorem.** The numbers $\binom{n}{k}$ can be computed with the rule $\binom{n}{k}=\binom{n-1}{k-1}+\binom{n-1}{k}$, and they satisfy $(a+b)^n=\sum_k\binom{n}{k}a^k b^{n-k}$. We will meet them again in chapter 2 in the **binomial distribution**.

### 1.6.3 Graphs: modeling relationships

A **graph** is a set of **vertices** (objects) and **edges** (links between them). Anything that is a "network" is a graph: friends on a social network, roads between cities, products often bought together, web pages connected by links.

Here is the graph of products **bought together** in the shop: two products are linked if at least one customer put them in the same basket. The five products are the bowl, the rug, the lamp, the tray and the cushion; the links are bowl—tray, bowl—rug, rug—lamp, rug—cushion and lamp—cushion. A graph can be stored as an **adjacency list**: for each vertex, the list of its neighbors.

| Vertex | Neighbors | Degree |
|---|---|---|
| bowl | tray, rug | 2 |
| rug | bowl, lamp, cushion | 3 |
| lamp | rug, cushion | 2 |
| tray | bowl | 1 |
| cushion | rug, lamp | 2 |


```python hide
products = ["bowl", "rug", "lamp", "tray", "cushion"]
edges = [("bowl", "tray"), ("bowl", "rug"), ("rug", "lamp"),
         ("rug", "cushion"), ("lamp", "cushion")]

# adjacency list: for each vertex, the list of its neighbors
neighbors = {p: [] for p in products}
for a, b in edges:
    neighbors[a].append(b)
    neighbors[b].append(a)

for p in products:
    print(f"{p:8s} -> {neighbors[p]}")
print("degrees:", {p: len(v) for p, v in neighbors.items()})
```
<!--output-->
```text
bowl     -> ['tray', 'rug']
rug      -> ['bowl', 'lamp', 'cushion']
lamp     -> ['rug', 'cushion']
tray     -> ['bowl']
cushion  -> ['rug', 'lamp']
degrees: {'bowl': 2, 'rug': 3, 'lamp': 2, 'tray': 1, 'cushion': 2}
```

The **degree** of a vertex is its number of neighbors: the rug (degree 3) is the most "connected" product, and so a good candidate for a cross-promotion.

**The adjacency matrix.** We can store the graph in a matrix $\mathbf{A}$: $A_{ij}=1$ if $i$ and $j$ are linked, 0 otherwise. With the order bowl, rug, lamp, tray, cushion:

$$\mathbf{A} = \begin{pmatrix} 0&1&0&1&0\\ 1&0&1&0&1\\ 0&1&0&0&1\\ 1&0&0&0&0\\ 0&1&1&0&0 \end{pmatrix}.$$

It is **symmetric**: if the bowl is linked to the rug, the rug is linked to the bowl.

```python hide
import numpy as np
idx = {p: i for i, p in enumerate(products)}
A = np.zeros((5, 5), dtype=int)
for a, b in edges:
    A[idx[a], idx[b]] = A[idx[b], idx[a]] = 1
print(A)
print("symmetric:", (A == A.T).all())
```
<!--output-->
```text
[[0 1 0 1 0]
 [1 0 1 0 1]
 [0 1 0 0 1]
 [1 0 0 0 0]
 [0 1 1 0 0]]
symmetric: True
```

> 📐 **A remarkable property: the powers of $\mathbf{A}$ count paths.** The element $(\mathbf{A}^k)_{ij}$ is the **number of paths of length $k$** between $i$ and $j$ (a path may pass through the same vertex more than once).
>
> *Proof for $k=2$.* By definition of the matrix product, $(\mathbf{A}^2)_{ij}=\sum_{m} A_{im}A_{mj}$. The term $A_{im}A_{mj}$ is 1 exactly when $i$—$m$ and $m$—$j$ are both edges, that is, when $m$ is a possible stop on the way. So the sum counts the possible stops, which are the two-step paths. The general case is proved by induction on $k$ with the same argument. $\blacksquare$

```python hide
A2 = A @ A
print("paths of length 2 between bowl and lamp:", A2[idx["bowl"], idx["lamp"]])
print("paths of length 2 between rug and rug  :", A2[idx["rug"], idx["rug"]])
A3 = np.linalg.matrix_power(A, 3)
print("trace of A^3 / 6 = number of triangles :", np.trace(A3) // 6)
```
<!--output-->
```text
paths of length 2 between bowl and lamp: 1
paths of length 2 between rug and rug  : 3
trace of A^3 / 6 = number of triangles : 1
```

Between the bowl and the lamp there is only one two-step path (bowl → rug → lamp). The rug has three paths of length 2 back to itself: that is its degree (go to a neighbor and come back). And the trace of $\mathbf{A}^3$ counts triangles (each triangle is counted 6 times: 3 starting vertices × 2 directions); here we find 1 triangle: rug–lamp–cushion. A triangle in a co-purchase graph points to a trio of products that sell well together.

### 1.6.4 Exploring a graph: breadth-first search

> 💡 **Intuition.** Throw a stone into water: the ripples first reach the direct neighbors, then the neighbors of the neighbors, and so on. **Breadth-first search** (*BFS*) explores a graph in the same way, "circle by circle". It finds the **shortest path** (in number of edges) between two vertices.

The algorithm uses a **queue** (first in, first out):

1. Put the starting vertex in the queue, with distance 0.
2. While the queue is not empty: remove the first vertex; for each of its neighbors not yet seen, record its distance (the vertex's distance + 1) and add it to the end of the queue.

```python hide
from collections import deque

def distances_from(start, neighbors):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for v in neighbors[current]:
            if v not in dist:
                dist[v] = dist[current] + 1
                queue.append(v)
    return dist

print(distances_from("tray", neighbors))
```
<!--output-->
```text
{'tray': 0, 'bowl': 1, 'rug': 2, 'lamp': 3, 'cushion': 3}
```

From the tray: the bowl is at distance 1, the rug at 2, the lamp and the cushion at 3. If a customer buys a tray, the shortest "recommendation chain" to a lamp goes through the bowl and then the rug.

> ✅ **Key takeaways (discrete mathematics and graphs).**
>
> - Sets: $\cup$, $\cap$, $\setminus$; Jaccard $=|A\cap B|/|A\cup B|$.
> - Multiplication principle; $n!$ orders; $\binom{n}{k}$ unordered selections; it explodes very quickly.
> - A graph = vertices + edges; store it as an **adjacency list** or an **adjacency matrix**.
> - $(\mathbf{A}^k)_{ij}$ = number of paths of length $k$ from $i$ to $j$.
> - BFS: circle-by-circle exploration, shortest paths on an unweighted graph.

> 📒 **Practice.** Workbook, chapter 1: application 1.11, exercise 1.10.
