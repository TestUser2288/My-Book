## 6.4 ➕ Going further: shell scripts, advanced environments and Docker

> 🧭 **Optional section.** It extends section 6.3 for those who want to **automate** their analyses (shell scripts), **isolate** their projects more finely, and discover **Docker**, the tool that packages a project with its whole system. You can go straight to 6.5 without losing the thread.

### 6.4.1 Writing a shell script

When you find yourself typing the same sequence of commands for the third time, you put it in a **shell script**: a text file containing commands, run in one go. Our first script shows, for a file of orders, the number of orders by channel. It introduces the basic ingredients: **arguments** (`$1` is the first argument, `$#` is how many there are), **variables**, a **test** (`if`), a **loop** (`for`) and **command substitution** (`$( … )` inserts the result of one command into another).

```bash
mkdir -p scripts
cat > scripts/report.sh <<'END'
#!/usr/bin/env bash
set -euo pipefail
[ "$#" -eq 1 ] || { echo "usage: $0 file.csv" >&2; exit 2; }
total=$(( $(wc -l < "$1") - 1 ))
echo "== $total orders in $1 =="
for channel in Shop Social Website; do
    echo "  $channel: $(grep -c "^$channel," "$1")"
done
END
bash scripts/report.sh data/orders.csv
```
<!--output-->
```text
== 400 orders in data/orders.csv ==
  Shop: 114
  Social: 138
  Website: 148
```

Let us go through this file:

- The first line, `#!/usr/bin/env bash`, is called the **shebang**: it says which program to run the file with. The lines that start with `#` are **comments**.
- `set -euo pipefail` is a **seat belt** that you put at the top of any serious script: `-e` stops the script at the first command that fails, `-u` refuses to use a variable that was never defined (often a typo), `-o pipefail` makes a pipeline fail if any of its commands fails (and not only the last one).
- The line `[ "$#" -eq 1 ] || { … }` checks that we received exactly one argument; otherwise it prints a usage message **on standard error** (`>&2`) and exits with code 2.
- `total=$(( $(wc -l < "$1") - 1 ))` computes the number of lines minus the header (the double parentheses `$(( … ))` do integer arithmetic).
- The `for` loop goes through each channel; `grep -c "^$channel,"` counts the lines **starting** with the channel's name followed by a comma.

A script can also be made directly executable. Run `chmod +x scripts/report.sh` once; from then on, `./scripts/report.sh` is enough to start it. It can also apply a process to **each file** in a group with a loop (the wildcard `*` stands for all the files matching a pattern, such as `data/*.csv`), or be chained with other scripts in a small **pipeline**.

### 6.4.2 Chaining steps: failing loudly

A real analysis project is a **chain of steps**: check the data, compute, produce the report. The crucial point is what happens when a step fails. With `set -e`, the script **stops dead** at the first failing step and returns an error code: you know immediately that something is wrong. Without this seat belt, it carries on as if nothing had happened, announces "done" and returns code 0 (success!) even though **nothing was computed**: the worst possible scenario, because nobody suspects that the report is empty or partial. Hence the rule: **a script that fails must fail loudly**. Application 6.8 of the workbook puts the two behaviors side by side.

> ⚠️ **The limits of the shell.** The shell is perfect for **chaining programs** and handling files and folders. But as soon as you need calculations, data structures or nontrivial logic, switch to Python: 300 lines of it will be more readable and more testable than 300 lines of shell. A practical rule: if the script goes beyond about fifty lines or needs arrays, it is a Python script.

### 6.4.3 Running a script unattended: `cron`

On Linux and macOS, the **cron** program runs commands at set times. You configure it by adding lines to the **cron table** (`crontab -e`). A line has five time fields (minute, hour, day of the month, month, day of the week) followed by the command. For example, to run our script every day at 7 a.m.:

```bash noexec
# minute hour day month weekday   command
0 7 * * *  cd ~/workshop/sales-study && bash scripts/report.sh data/orders.csv
```

(*Not run: the cron table belongs to the machine's user, and the result would only be visible at 7 a.m.*) The `*` means "all values". On Windows, the equivalent is the *Task Scheduler*. In the cloud, people use richer orchestration services (such as Airflow), which you will meet in the later volumes of the series.

### 6.4.4 Isolating more finely: several versions of the same library

In 6.3.6, we said that separate projects may need **different versions** of the same library: two virtual environments coexist without getting in each other's way, each with **its own** version, requested with `==` in the installation command (application 6.9 of the workbook demonstrates it). In a `requirements.txt` file, the **version numbers** can be written more or less strictly:

| Written as | Meaning |
|---|---|
| `pandas==3.0.0` | exactly this version (maximum reproducibility) |
| `pandas>=3.0,<4` | any 3.x version, from 3.0 onwards |
| `pandas` | any version (not recommended: the result changes over time) |

The good practice to remember: **`==` to reproduce a result** (a report delivered to a client, an article), a **range** for a library under development that must stay compatible with others. Two alternative tools you will come across (*not run here: not installed*):

```bash noexec
conda create --name sales-study python=3.13 pandas   # conda also installs Python itself
uv venv && uv pip install -r requirements.txt        # uv: a very fast installer, compatible with pip
```

### 6.4.5 Docker: packaging the project with its system

A virtual environment isolates the **Python libraries**. But your analysis may depend on something else: a precise version of Python, a system library, a tool such as R, a configuration. "It works on my machine!" is still possible. **Docker** solves this problem by packaging the project with **its whole base operating system**, in a kind of mini virtual computer called a **container**.

> 💡 **An analogy.** A virtual environment is a **personal shelf** in a shared kitchen: your ingredients are yours, but the kitchen (the system) belongs to everyone. Docker is a **meal delivered in a sealed box**: the box contains the food, the cutlery and even the table. Wherever you open the box, the meal is identical.

Three words to remember:

- An **image** is the frozen **template**: the base system, Python, your libraries, your code. You build it once from a **recipe** (the `Dockerfile`).
- A **container** is a **running instance** of an image. You can start ten of them from the same image.
- A **registry** (such as *Docker Hub*) is a warehouse of images, a bit like GitHub for code: you find ready-to-use images there (`python`, `postgres`, `jupyter`…).

Here is the `Dockerfile` of an analysis project like ours:

```dockerfile
# a ready-made Python image
FROM python:3.13-slim
# the working folder in the container
WORKDIR /app
# the list of libraries, installed during the build
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# then the rest of the project
COPY . .
# the command launched when the container starts
CMD ["python", "src/summary.py", "data/orders.csv"]
```

`FROM` chooses the base, `WORKDIR` sets the folder, `COPY` copies files from your machine to the image, `RUN` runs a command **during the build**, `CMD` defines what the container will do **at startup**. The order of the lines matters: Docker caches each step, and copying `requirements.txt` **before** the code avoids reinstalling the libraries every time a script changes. You build, then you run:

```bash noexec
docker build -t sales-study .          # builds the image from the Dockerfile
docker run --rm sales-study            # starts a container, removes it at the end
docker run --rm -v "$PWD/reports:/app/reports" sales-study   # shares the reports/ folder
```

The third command shows an essential point: a container is **ephemeral**, and what it writes disappears with it. To get results out, you **mount** a folder of your machine in the container (`-v` option).

> ⚠️ **Not run, honestly.** Docker is not available in the environment where this book was written. Let us check rather than assume:

```bash
command -v docker || echo "docker: missing from this environment"
```
<!--output-->
```text
docker: missing from this environment
```

The `Dockerfile` and the commands above are therefore given **without output**, and were not tested here. They follow the standard pattern of Docker's documentation; if you try them, a syntax or version error is possible, and the error message will guide you.

> 🧭 **Docker in data science: what is it for?** (1) **Reproducing** an analysis years later, identically. (2) **Deploying** a model on a server (volume III). (3) **Working as a team** without everyone having to install the same software stack. (4) Easily launching complex software (a database, Jupyter) without installing it: `docker run postgres`. The cost: a learning curve and bulky images (from a few hundred MB to several GB).

> ✅ **Key takeaways**
> - A **shell script** stores commands in a file: shebang, arguments (`$1`, `$#`), `if`, `for`, `$(…)`. Start it with `set -euo pipefail` so that it fails **loudly**.
> - For anything that is calculation or complex logic, switch to Python; keep the shell for **chaining**.
> - `cron` runs commands at set times (5 time fields + command).
> - Several virtual environments can contain **different versions** of the same library; `==` pins a version, `>=,<` bounds it.
> - **Docker** packages a project with its system (image → container). Here: concepts and recipe given, but **not run**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.8 and 6.9, exercises 6.7 and 6.8.
