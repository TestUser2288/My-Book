## 5.5 ➕ Going further: NoSQL databases (MongoDB, Redis)

> 🧭 **Optional section.** The rest of the book does not depend on this section. It gives you the map of the territory "beyond relational", useful if you read job ads (MongoDB, Redis, Cassandra and Neo4j are often mentioned) or if a project one day puts you in front of one of these databases.

> ⚠️ **Honesty about execution.** MongoDB and Redis are **servers** that are not installed in the environment used to build this book. The commands meant for them are therefore marked **not run**: they have no output, and we do not claim to have seen one. Instead, we reproduce their **logic** with Python and JSON, which we do run, so that you can see *what* the data and the queries *look like*.

> 💡 **Intuition.** "NoSQL" stands for "*Not only SQL*". It is not *one* model, but a family of databases born in the 2000s at web giants (Google, Amazon, Facebook), whose needs were poorly served by relational databases: **billions** of records spread over **hundreds of machines**, data of **varied shapes** that change all the time, response times of **a few milliseconds**.

### 5.5.1 Why leave the relational model?

The relational model is excellent, but it has its costs: the **schema is rigid** (adding a field to a table of 10 billion rows is a heavy operation), **joins are expensive** when the data are spread over several machines, and the **ACID guarantees** (5.4.6) slow things down. NoSQL databases make different trade-offs. There are four main families:

| Family | Idea | Examples | Typical use case |
|---|---|---|---|
| **Key–value** | a huge dictionary: you retrieve a value by its key, very fast | **Redis**, DynamoDB | cache, shopping carts, sessions, counters, leaderboards |
| **Documents** | nested JSON documents, of free form | **MongoDB**, CouchDB | catalogs, profiles, content, semi-structured data |
| **Wide columns** | giant distributed tables, very fast writes | Cassandra, HBase | logs, sensor readings, histories |
| **Graphs** | nodes and relationships as first-class citizens | Neo4j | social networks, recommendations, fraud detection |

> 📐 **The CAP theorem (Brewer, 2000; proved by Gilbert and Lynch, 2002).** In a data system **distributed** over several machines, you cannot guarantee the following three properties at the same time: **C**onsistency (all readers see the latest write), **A**vailability (every request receives a response), and **P**artition tolerance (the system keeps working when the network between machines is cut). Since network cuts **do happen** (you cannot rule them out), you have to choose when one occurs: **consistency** (refuse to answer rather than give out-of-date data) or **availability** (answer, even if the data are slightly old: this is called *eventual consistency*). Classic relational databases lean toward consistency; many NoSQL databases, toward availability. Neither is "better" or "worse": it is a **design choice** that depends on the application (a bank transfer requires consistency; the number of "likes" on a post can be approximate for a few seconds).

### 5.5.2 Document databases: the example of MongoDB

In a document database, an order is not spread over several tables: it is **a single JSON document** that contains everything (the customer, the lines), **nested**. Here, built from our relational database (by a short program run behind the scenes; application 5.10 in the workbook goes through it), is the document for order no. 3, the one with three lines in 5.1.3:

```python hide
import json

lines_by_order = {}
lines_query = """
    SELECT l.order_id, p.name, cat.name, l.quantity, l.unit_price
    FROM order_lines AS l
    JOIN products AS p ON p.product_id = l.product_id
    JOIN categories AS cat ON cat.category_id = p.category_id
    ORDER BY l.order_id, l.product_id"""
for order_id, product, category, quantity, price in con.execute(lines_query):
    lines_by_order.setdefault(order_id, []).append(
        {"product": product, "category": category, "quantity": quantity, "price": price})
orders_query = """
    SELECT o.order_id, o.order_date, o.channel, o.amount, c.customer_id, c.first_name, c.last_name, c.city
    FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id
    ORDER BY o.order_id"""
documents = [
    {"_id": i, "date": date, "channel": channel, "amount": amount,
     "customer": {"id": customer_id, "name": f"{first_name} {last_name}", "city": city},
     "lines": lines_by_order[i]}
    for i, date, channel, amount, customer_id, first_name, last_name, city in con.execute(orders_query)
]
```

```python hide-code
d = documents[2]                                      # order no. 3 from 5.1.3
dump = lambda x: json.dumps(x, ensure_ascii=False)
print(len(documents), "documents; the third one:")
print('{"_id": %d, "date": %s, "channel": %s, "amount": %s,' % (d["_id"], dump(d["date"]), dump(d["channel"]), d["amount"]))
print(' "customer": %s,' % dump(d["customer"]))
print(' "lines": [' + ",\n           ".join(dump(l) for l in d["lines"]) + "]}")
```
<!--output-->
```text
400 documents; the third one:
{"_id": 3, "date": "2025-01-04", "channel": "Social", "amount": 88.2,
 "customer": {"id": 3, "name": "Adam Miller", "city": "City F"},
 "lines": [{"product": "Ceramic bowl", "category": "Pottery", "quantity": 1, "price": 17.84},
           {"product": "Hand-painted vase", "category": "Pottery", "quantity": 1, "price": 64.42},
           {"product": "Olive oil soap", "category": "Cosmetics", "quantity": 1, "price": 5.94}]}
```

This document **contains everything needed** to display the order: no join to make, a single read is enough. This is the central argument for document databases: what is read together is stored together. You query them with filters on the fields, including inside nested lists. Here is "the orders of at least \$100 that contain a piece of jewelry", first the MongoDB way (filters are described with documents):

```javascript noexec
// Not run: requires a MongoDB server.
db.orders.countDocuments({
  amount: { $gte: 100 },
  "lines.category": "Jewelry"
})
```

A short Python program (run behind the scenes) applies the same logic, a filter on the nested fields, to our documents; let us compare its result with the **relational** answer (the SQL join of 5.2) to check that we do get the same thing:

```python hide-code
with_jewelry = [d["_id"] for d in documents
                if d["amount"] >= 100 and any(l["category"] == "Jewelry" for l in d["lines"])]

sql = """SELECT COUNT(DISTINCT o.order_id)
         FROM orders AS o
         JOIN order_lines AS l ON l.order_id = o.order_id
         JOIN products AS p ON p.product_id = l.product_id
         WHERE o.amount >= 100 AND p.category_id = 3"""
print("document version (Python)  :", len(with_jewelry))
print("relational version (SQL)   :", con.execute(sql).fetchone()[0])
```
<!--output-->
```text
document version (Python)  : 27
relational version (SQL)   : 27
```

Same result, two philosophies: in one, you **rebuild** the links when reading (join); in the other, you **pre-assembled** them when writing (nesting).

Note that you do not even need to leave SQLite to play with documents: it can store JSON in a text column and query it with the functions `json_extract` and `json_each`. So can PostgreSQL (with the `jsonb` type), which allows a mix of both worlds. Let us put the 400 documents in a table `ex_docs` (one column of JSON text) and query it.

```python hide
con.execute("CREATE TABLE ex_docs (doc TEXT)")
con.executemany("INSERT INTO ex_docs VALUES (?)", [(json.dumps(d, ensure_ascii=False),) for d in documents])
con.commit()
```

```sql
SELECT json_extract(doc, '$.channel')                      AS channel,
       COUNT(*)                                            AS orders,
       ROUND(AVG(json_extract(doc, '$.amount')), 2)        AS average_order
FROM ex_docs
GROUP BY channel
ORDER BY channel;
```
<!--output-->
```text
channel  orders  average_order
   Shop     114          74.81
 Social     138          49.01
Website     148          59.50
```

We find the average order values per channel from 5.2.4 again. (`'$.channel'` is a *path* inside the document; `$.customer.city` would reach a nested field.) The same jewelry question, with `json_each`, which "unfolds" the list of lines:

```sql
SELECT COUNT(*) AS jewelry_orders_over_100
FROM ex_docs
WHERE json_extract(doc, '$.amount') >= 100
  AND EXISTS (SELECT 1 FROM json_each(ex_docs.doc, '$.lines') AS l
              WHERE json_extract(l.value, '$.category') = 'Jewelry');
```
<!--output-->
```text
 jewelry_orders_over_100
                      27
```

For a full aggregate, MongoDB uses a **pipeline** of steps that follow one another (the same spirit as the CTEs of 5.3):

```javascript noexec
// Not run: revenue and number of orders per channel, for orders of $100 and above.
db.orders.aggregate([
  { $match: { amount: { $gte: 100 } } },
  { $group: { _id: "$channel", revenue: { $sum: "$amount" }, orders: { $sum: 1 } } },
  { $sort: { revenue: -1 } }
])
```

**The other side of the coin: redundancy.** Each document contains the customer's city. How many documents would have to be changed if Sam Foster (customer no. 2) moved? A count run behind the scenes gives the answer:

```python hide
to_update = sum(1 for d in documents if d["customer"]["id"] == 2)
print("documents to change for a single move:", to_update)
con.execute("DROP TABLE ex_docs")
con.commit()
```
<!--output-->
```text
documents to change for a single move: 23
```

**Twenty-three documents** (as many as this customer's orders)! This is exactly the update anomaly of 5.4.1: by choosing **nesting**, you accept **redundancy**, and it is up to the application to manage it. In the world of documents, you decide case by case what to nest (what is read together and rarely changes) and what to reference (what changes often). No model is free.

### 5.5.3 Key–value databases: the example of Redis

**Redis** is the simplest of models: a giant dictionary **in memory** (hence extremely fast: hundreds of thousands of operations per second). You store values under a key: `SET key value`, `GET key`. It also offers practical types: counters, lists, sets, **sorted sets** (leaderboards). Here are a few typical commands for an online shop:

```bash noexec
# Not run: requires a Redis server.
redis-cli SET cart:2 '{"items": 3, "total": 88.2}' EX 3600         # customer 2's cart, expires in 1 hour
redis-cli GET cart:2
redis-cli INCR visits:home_page                                    # atomic counter
redis-cli ZADD customer_ranking 1874.3 "Sam Foster" 1701.7 "Wes Harris"   # set sorted by score
redis-cli ZREVRANGE customer_ranking 0 2 WITHSCORES                # the top 3
```

The number one use case is the **cache**: storing the result of a slow query (for example the revenue dashboard) so as not to recompute it on every visit. Imagine seven requests in a row (Website, Website, Shop, Website, Shop, Social, Website): the first time a channel is requested, the SQL query is run (*cache miss*) and its result is stored in a dictionary; the following times, the answer comes straight from the "cache" (*cache hit*). Result: seven requests, only **three** SQL queries (application 5.11 in the workbook programs this little cache). The classic problem remains: **when does the cache expire?** (If a new order arrives, the cached value becomes wrong.) Redis solves this with a **time to live** (`EX 3600`, as above): the key erases itself. A famous quip sums up the difficulty: "*there are only two hard things in computer science: cache invalidation and naming things.*"

### 5.5.4 So, which one to choose?

| Criterion | Relational (SQL) | NoSQL |
|---|---|---|
| Data structure | stable, well defined | variable, evolving |
| Relationships between data | many (joins) | few, or nested |
| Consistency | strong (ACID) | often "eventual" |
| Queries | very rich (SQL) | more limited, specialized |
| Volume | from small to very large | designed for the very large, distributed |
| Data analysis | **excellent** | often has to be exported first |

For a data scientist, the practical answer is this. **Start with relational** (PostgreSQL in particular: reliable, free, and able to store JSON): it meets the vast majority of needs, and analysis is most comfortable there. Move to NoSQL only when a specific need requires it (ultra-fast cache, distributed volume, free-form data, graphs). In large companies, in fact, you often find **several databases at once** (this is called *polyglot persistence*): a relational DBMS for orders, Redis for the cache, a document engine for the catalog, a data warehouse for analysis. As an analyst, you will often be the one who **brings them together**, hence the value of knowing each of these families.

> 📒 **Practice.** Workbook, chapter 5: applications 5.10 (JSON documents) and 5.11 (a cache in Python).

> ✅ **Key takeaways**
>
> - **NoSQL** = "not only SQL": four families (key–value, documents, columns, graphs), born for **very large volume**, a **flexible** schema and **distribution**.
> - The **CAP theorem** forces a choice, when the network is cut, between consistency and availability.
> - A **document** database nests what is read together: reading without joins, but **redundancy** to manage (the update anomaly of 5.4.1).
> - A **key–value** database (Redis) is an ultra-fast dictionary, ideal as a **cache**; the whole art is knowing when to expire it.
> - In practice: **start with relational**, choose NoSQL when a specific need demands it.
> - The MongoDB and Redis commands in this section have **not** been run; their logic was reproduced and checked in Python/SQLite.
