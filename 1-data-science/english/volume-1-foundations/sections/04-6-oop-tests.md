## 4.6 ➕ Going further: object-oriented programming, clean code and tests

> 🧭 **Optional section.** You can have a whole career as an analyst with functions, lists and pandas tables. But as soon as your code exceeds a few dozen lines, or a colleague (or you, six months from now) has to reread it, three tools are life-changing: **grouping** the data and operations that belong together (*objects*), **writing clearly** (*clean code*), and **checking automatically** that the code does what you think it does (*tests*). This section presents them on a concrete example: the cart of one of the shop's customers.

For the tests, we write real Python **files** and run them from a terminal, exactly as you would on your own machine: the command `cat > file <<'EOF' … EOF` creates a file with the text that follows, and `python -m pytest` runs the tests. (Section 6.3 covers the terminal in detail.) The shop's complete module and its test suite are given in the workbook; here, we show only the useful passages.

### 4.6.1 Why objects? The trouble with dictionaries

> 💡 **Intuition.** Until now, a cart could be a simple list of prices. But a cart is more than a list: it also means *"knowing how to compute its total, add an item, refuse a negative quantity"*. An **object** is a small package that contains both **data** (its *attributes*) and the **operations** that go with them (its *methods*). Its **class** is the mold that produces these objects, just as a sewing pattern produces dresses.

Let us see why this is useful. Here is a cart represented "by hand" with a dictionary, and a function that computes the total:

```python
cart = {"soap": (20.0, 2), "tray": (30.0, 1)}      # name -> (price before tax, quantity)
total_before_tax = lambda c: sum(price * qty for price, qty in c.values())

print("total before tax:", total_before_tax(cart))
cart["tray"] = (30.0, -3)                           # a typing error…
print("total before tax:", total_before_tax(cart), "  <- nobody warned us!")
```
<!--output-->
```text
total before tax: 70.0
total before tax: -50.0   <- nobody warned us!
```

Nothing protects the dictionary: a negative quantity slips through silently, and the total becomes wrong **without any error**. This is the worst possible case for an analyst (a wrong result that looks normal). With a class, we decide **in one single place** what is allowed.

### 4.6.2 Your first class

Let us start with the "long" version, an ordinary class, to understand the mechanics:

```python
class Item:
    def __init__(self, name, price_before_tax):      # called when the object is created
        self.name = name                             # self = the object being created
        self.price_before_tax = price_before_tax

    def price_with_tax(self):                        # a method: a function of the object
        return round(self.price_before_tax * 1.19, 2)

soap = Item("soap", 20.0)
print(soap.name, soap.price_before_tax, soap.price_with_tax())
```
<!--output-->
```text
soap 20.0 23.8
```

Read it line by line:

- `class Item:` defines the mold.
- `__init__` is the **constructor**: Python calls it when you write `Item("soap", 20.0)`. The first parameter, `self`, refers to the object being built; we attach the attributes to it (`self.name`, `self.price_before_tax`).
- `price_with_tax` is a **method**: you call it with a dot, `soap.price_with_tax()`, and `self` is passed automatically.
- One flaw of this version: if you write `print(soap)`, the display `<__main__.Item object at 0x…>` says nothing useful (and the memory address changes at each run).

Writing `__init__` and a readable display for every class soon becomes repetitive. That is the role of **dataclasses** (`@dataclass`): Python writes the constructor, a readable display and the `==` comparison for you.

```python
from dataclasses import dataclass

@dataclass
class Item:
    name: str
    price_before_tax: float

a, b = Item("soap", 20.0), Item("soap", 20.0)
print(a)                 # a readable display, made automatically
print("a == b?", a == b)
```
<!--output-->
```text
Item(name='soap', price_before_tax=20.0)
a == b? True
```

Two items with the same attributes are equal: this is what we expect from a "value". Two lines of declarations have replaced some fifteen lines of code.

### 4.6.3 The module's specification

We will build the shop's module in 4.6.5, in two stages: first a discount function, deliberately written **too quickly** (a chance to discover tests), then the classes. But before writing any code, let us set down the rules.

Here are the business rules, which we will check **by hand** before coding:

- the tax rate is 19%;
- a cart of 2 soaps at \$20 and 1 tray at \$30 is worth $2\times 20+30=70$ dollars before tax, that is $70\times1.19=83.30$ dollars with tax;
- with a 10% discount on the price before tax: $70\times0.90=63$ dollars before tax, that is $63\times1.19=74.97$ dollars with tax;
- on the website, delivery costs \$7, and is **free** if the cart reaches \$100 with tax; in the shop, pickup is free.

### 4.6.4 Clean code: readable above all

> 💡 **Intuition.** Code is read far more often than it is written. The goal is not to "get a program to work", but to make it **understandable** to someone who was not there when you wrote it (including you, six months from now). Five habits are enough for 90% of the result:

1. **Names that speak.** `total_with_tax` rather than `t`, `discount` rather than `d`. A long, clear name is better than a comment.
2. **Short functions that do one thing.** If you need the word "and" to describe what a function does, cut it in two.
3. **No magic numbers.** Write `TAX = 0.19` once at the top of the file, not `1.19` in fifteen places (the day the rate changes, you will not miss any of them).
4. **A docstring**: a sentence between triple quotes under the `def` or `class` line, which says *what* the function does. It is displayed by `help(...)`.
5. **Type annotations** (`name: str`, `-> float`): they document what the function expects and returns.

> ⚠️ **Type annotations are not checked at run time.** Python reads them but does not enforce them. They are hints for humans and for checking tools (such as `mypy`). Look:

```python
def double(x: int) -> int:
    return x * 2

print(double(21), double("ab"))      # a string is not an integer… and yet, no error
```
<!--output-->
```text
42 abab
```

> ⚠️ **Classic pitfall: the mutable default argument.** A default value such as `[]` is created **only once**, when the function is defined, and then shared by all the calls. This is one of the most frequent mistakes in Python:

```python
def bad_add(item, cart=[]):          # BAD: the list is shared between calls
    cart.append(item)
    return cart

print(bad_add("soap"), bad_add("tray"))
```
<!--output-->
```text
['soap', 'tray'] ['soap', 'tray']
```

With the faulty version, the second cart *also contains the soap* from the first: two customers end up with the same cart. The correct version writes `cart=None` in the signature, then `if cart is None: cart = []` in the body of the function (we then get `['soap']` and `['tray']`). You will meet this pattern again in dataclasses in the form `field(default_factory=list)`.

### 4.6.5 Testing your code: the safety net

> 💡 **Intuition.** A **unit test** is a small program that calls a function with inputs for which **you know the right answer**, and checks that the function returns that answer. You write tests once; they replay in one second after every change. If a test turns red, you know *what* you have just broken, *right away*, and not a month later when reading a wrong report.

The universal pattern of a test is called **Arrange – Act – Assert**: **prepare** the data (*arrange*), **run** the function (*act*), **check** the result (*assert*). We use **pytest**, the standard tool: all you need is to write functions whose names start with `test_` and put `assert` statements in them.

**Step 1: a discount function, written too quickly.** A test expects \$60 for \$80 with a 25% discount:

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    return price - rate
EOF
cat > test_discounts.py <<'EOF'
from discounts import discounted_price

def test_discount_of_25_percent():
    assert discounted_price(80.0, 0.25) == 60.0      # 80 * (1 - 0.25) = 60
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_discounts.py 2>&1 | grep -E "^E |passed|failed" | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
E   assert 79.75 == 60.0
E    +  where 79.75 = discounted_price(80.0, 0.25)
1 failed
```

The test has done its job: the function subtracts the *rate* (\$0.25!) instead of applying the percentage. The message shows the line at fault, the value obtained (79.75) and the value expected (60). Note that a second test, `discounted_price(80.0, 0.0) == 80.0`, would pass: wrong code can succeed on a special case, which shows why **a single test is not enough**.

**Step 2: fix it, run again.**

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    if not 0 <= rate <= 1:
        raise ValueError(f"the rate must be between 0 and 1, got {rate}")
    return price * (1 - rate)
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_discounts.py 2>&1 | grep -E "passed|failed" | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
1 passed
```

The test is green. Notice that we also added a **validation**: a rate of 25 (instead of 0.25) would raise a clear error rather than produce a negative price.

> 💡 **An expert's reflex: write the test *before* the fix.** When you discover a bug, first write a test that catches it (it is red), then fix the code (it turns green). That bug will never come back without someone noticing. This discipline is called **test-driven development** (*TDD*).

**Step 3: the shop's module.** It contains four classes (an item, a cart, an order in the shop, an order on the website), with docstrings, type annotations, validation and a constant for the tax rate (about sixty lines, given in the workbook). Here are the passages that illustrate this section:

```bash hide
cat > shop.py <<'EOF'
"""Minimal object model of the shop."""
from dataclasses import dataclass, field

from discounts import discounted_price

TAX = 0.19
FREE_SHIPPING_THRESHOLD = 100.0     # $, cart with tax
WEBSITE_SHIPPING_FEE = 7.0          # $


@dataclass(frozen=True)             # frozen: an item can no longer be modified once created
class Item:
    """A catalog item: a name and a price before tax ($)."""
    name: str
    price_before_tax: float

    def __post_init__(self) -> None:
        if self.price_before_tax < 0:
            raise ValueError(f"negative price for {self.name!r}: {self.price_before_tax}")


@dataclass
class Cart:
    """A cart: (item, quantity) lines."""
    lines: list = field(default_factory=list)

    def add(self, item: Item, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("the quantity must be strictly positive")
        self.lines.append((item, quantity))

    def __len__(self) -> int:           # len(cart) = total number of units
        return sum(quantity for _, quantity in self.lines)

    def total_before_tax(self) -> float:
        return sum(item.price_before_tax * quantity for item, quantity in self.lines)

    def total_with_tax(self, discount: float = 0.0) -> float:
        """Total with tax rounded to the cent, after a discount on the price before tax."""
        return round(discounted_price(self.total_before_tax(), discount) * (1 + TAX), 2)


class Order:
    """An order in the shop: free pickup."""

    def __init__(self, cart: Cart) -> None:
        self.cart = cart

    def shipping_fee(self) -> float:
        return 0.0

    def amount_due(self) -> float:
        return round(self.cart.total_with_tax() + self.shipping_fee(), 2)


class WebsiteOrder(Order):
    """An order on the website: $7 delivery, free from $100 with tax."""

    def shipping_fee(self) -> float:
        if self.cart.total_with_tax() >= FREE_SHIPPING_THRESHOLD:
            return 0.0
        return WEBSITE_SHIPPING_FEE
EOF
echo "module written: $(wc -l < shop.py) lines"
```
<!--output-->
```text
module written: 62 lines
```

```python noexec
@dataclass(frozen=True)             # frozen: an item can no longer be modified once created
class Item:
    name: str
    price_before_tax: float

    def __post_init__(self):
        if self.price_before_tax < 0:
            raise ValueError(f"negative price for {self.name!r}")

class Order:                        # an order in the shop: free pickup
    def __init__(self, cart):
        self.cart = cart
    def shipping_fee(self):
        return 0.0
    def amount_due(self):
        return round(self.cart.total_with_tax() + self.shipping_fee(), 2)

class WebsiteOrder(Order):          # inheritance: we redefine only what changes
    def shipping_fee(self):
        return 0.0 if self.cart.total_with_tax() >= 100.0 else 7.0
```

A few points to help you read it:

- `frozen=True` makes the item **immutable**: you cannot write `item.price_before_tax = -5` afterwards. Fewer possible bugs.
- `__post_init__` is called right after the constructor generated by the dataclass: it is the ideal place to **validate** the data.
- `__len__` is a **special method** (you recognize them by their double underscores): it makes `len(cart)` work.
- `WebsiteOrder(Order)` is an example of **inheritance**: the child class takes everything from the parent class and **redefines** only what changes, here `shipping_fee`. The method `amount_due`, written only once in `Order`, calls `self.shipping_fee()` and automatically gets the right behavior for the type of object: this is **polymorphism**.

> 💡 **When should you use inheritance?** Sparingly. Two classes where one "*is a kind of*" the other (a website order *is an* order): yes. Simply to reuse code, prefer **composition** (an object that *contains* another, as `Order` contains a `Cart`). Many data science projects need nothing more than functions and dataclasses.

**Step 4: the module's tests.** Each business rule checked by hand above becomes a test (there are ten in the complete module). The decorator `@pytest.fixture` prepares the example cart (the *arrange* step); `pytest.approx` compares decimal numbers with a small tolerance (remember section 1.5: `0.1 + 0.2 != 0.3` in binary!); `@pytest.mark.parametrize` replays the same test with several values. Here are two tests, then the complete suite:

```bash hide
cat > test_shop.py <<'EOF'
import pytest

from shop import Cart, Item, Order, WebsiteOrder


@pytest.fixture
def cart():
    """The example cart: 2 soaps at $20 + 1 tray at $30."""
    c = Cart()
    c.add(Item("soap", 20.0), 2)
    c.add(Item("tray", 30.0))
    return c


def test_number_of_units(cart):
    assert len(cart) == 3


def test_total_before_tax(cart):
    assert cart.total_before_tax() == 70.0


def test_total_with_tax(cart):
    assert cart.total_with_tax() == pytest.approx(83.30)


def test_total_with_tax_and_discount(cart):
    assert cart.total_with_tax(discount=0.10) == pytest.approx(74.97)


@pytest.mark.parametrize("quantity", [0, -2])
def test_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        Cart().add(Item("soap", 20.0), quantity)


def test_negative_price_rejected():
    with pytest.raises(ValueError):
        Item("gift", -1.0)


def test_shop_pickup_is_free(cart):
    assert Order(cart).amount_due() == pytest.approx(83.30)


def test_delivery_charged_below_threshold(cart):
    # $83.30 < $100: $7 fee -> $90.30
    assert WebsiteOrder(cart).amount_due() == pytest.approx(90.30)


def test_delivery_free_above_threshold(cart):
    cart.add(Item("gift set", 20.0))     # $90 before tax -> $107.10 with tax
    assert WebsiteOrder(cart).amount_due() == pytest.approx(107.10)
EOF

python -m pytest -v --color=no --tb=short -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | grep -v -E "^(platform|rootdir|cachedir|plugins|configfile)"
```
<!--output-->
```text
============================= test session starts ==============================
collecting ... collected 11 items

test_discounts.py::test_discount_of_25_percent PASSED                    [  9%]
test_shop.py::test_number_of_units PASSED                                [ 18%]
test_shop.py::test_total_before_tax PASSED                               [ 27%]
test_shop.py::test_total_with_tax PASSED                                 [ 36%]
test_shop.py::test_total_with_tax_and_discount PASSED                    [ 45%]
test_shop.py::test_invalid_quantity[0] PASSED                            [ 54%]
test_shop.py::test_invalid_quantity[-2] PASSED                           [ 63%]
test_shop.py::test_negative_price_rejected PASSED                        [ 72%]
test_shop.py::test_shop_pickup_is_free PASSED                            [ 81%]
test_shop.py::test_delivery_charged_below_threshold PASSED               [ 90%]
test_shop.py::test_delivery_free_above_threshold PASSED                  [100%]

============================== 11 passed ==============================
```

```python noexec
@pytest.fixture
def cart():                                     # Arrange: the example cart
    c = Cart()
    c.add(Item("soap", 20.0), 2)
    c.add(Item("tray", 30.0))
    return c

def test_total_with_tax(cart):                  # Act + Assert
    assert cart.total_with_tax() == pytest.approx(83.30)

@pytest.mark.parametrize("quantity", [0, -2])   # the same test, replayed with several values
def test_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        Cart().add(Item("soap", 20.0), quantity)
```

```bash
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | tail -1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
11 passed
```

The eleven tests (ten for the module, one for the discount) pass: each green test is a promise kept. They check the calculations done by hand: $83.30$, $74.97$, $83.30+7=90.30$, and the cart of $90$ dollars before tax, which is worth $90\times1.19=107.10$ dollars with tax, hence free delivery.

> 🧪 **What happens if we break the code?** Let us change the free delivery threshold to \$1,000 in the module (a plausible typo: one zero too many) and run the tests again: only one turns red ("1 failed, 10 passed"), the one that protects precisely this rule; when we put the right value back, we get "11 passed" again.

```bash hide
sed -i 's/FREE_SHIPPING_THRESHOLD = 100.0/FREE_SHIPPING_THRESHOLD = 1000.0/' shop.py
python -m pytest -q --color=no --tb=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -2
sed -i 's/FREE_SHIPPING_THRESHOLD = 1000.0/FREE_SHIPPING_THRESHOLD = 100.0/' shop.py   # put the right value back
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -1
```
<!--output-->
```text
FAILED test_shop.py::test_delivery_free_above_threshold - assert 114.1 == 107...
1 failed, 10 passed
11 passed
```

This is the value of a test suite: an "innocent" change is detected **immediately**, with the name of the test and the rule that was broken.

### 4.6.6 Testing an analysis function

Tests are not only for classes: a data analysis function deserves the same care, especially if it will be reused in a report. Take the average order value by channel (the same calculation as in chapter 3, `orders.groupby("channel")["amount"].mean()`). We test it on a **small table whose answer we know by hand**: two Website orders of \$10 and \$30 (mean $(10+30)/2=20$) and one Shop order of \$50 (mean 50). If the function returns anything else, a test turns red. The function is then **named, documented and protected**. In a real project, you put the code in a `src/` folder and the tests in a `tests/` folder; the `pytest` command then finds the `test_*.py` files on its own (section 6.1 shows how to keep them under Git). Application 4.7 in the workbook does this exercise in full.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (the shop's module and its tests); exercise 4.13 (a unit test aimed at the boundary).

> ✅ **Key takeaways (objects, clean code, tests).**
>
> - A **class** groups **data** (attributes) and **operations** (methods); `self` refers to the current object. A **dataclass** generates the constructor, the display and the equality for you.
> - **Validate** the data on the way in (`__post_init__`, `raise ValueError`): a clear error is better than a silent wrong result.
> - **Inheritance**: the child class redefines only what changes; **composition**: one object contains another. When in doubt, prefer composition.
> - **Clean code**: names that speak, short functions, named constants (`TAX`), docstrings, type annotations (not checked at run time), no `[]` as a default value.
> - **Unit test** = Arrange, Act, Assert. With **pytest**: `test_…` functions, `assert`, `pytest.approx` for decimals, `pytest.raises` for expected errors, `@pytest.mark.parametrize` for several cases.
> - Found a bug? First write the test that catches it, then fix it.
