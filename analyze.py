#!/usr/bin/env python3
"""Prints which languages and tools you actually commit to, across every repo `gh` can see
(personal + org, private included). Copy the numbers into render.py by hand.
Needs: gh logged in with the `repo` and `read:org` scopes."""
# ponytail: default branch only, author matched by GitHub login; tools found by regex over manifests (rough).
import collections, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ME = sys.argv[1] if len(sys.argv) > 1 else "dimakohanskyi"
TOOLS = {
    "Django": r"\bdjango\b", "FastAPI": r"fastapi", "Flask": r"\bflask\b", "Celery": r"\bcelery\b",
    "aiogram": r"aiogram", "Selenium": r"selenium", "SQLAlchemy": r"sqlalchemy", "Pydantic": r"pydantic",
    "React": r'"react"', "Next.js": r'"next"', "Vite": r'"vite"', "Tailwind": r"tailwindcss",
    "Express": r'"express"', "Wails": r"wailsapp", "GraphQL": r"graphql|gqlgen|apollo",
    "gin": r"gin-gonic", "echo": r"labstack/echo", "gRPC": r"grpc|protobuf",
    "Postgres": r"pgx|lib/pq|psycopg|postgres", "ClickHouse": r"clickhouse", "Redis": r"redis",
    "MongoDB": r"mongo", "Kafka": r"kafka|sarama", "RabbitMQ": r"rabbitmq|amqp", "web3": r"web3|ethers|viem",
    "Solana": r"solana", "Prometheus": r"prometheus", "Docker": r"Dockerfile|docker-compose",
    "GitHub Actions": r"^\.github/workflows/", "Nginx": r"nginx", "Stripe": r"stripe",
}
MANIFEST = re.compile(r"(^|/)(package\.json|go\.mod|requirements[^/]*\.txt|pyproject\.toml|Cargo\.toml|docker-compose[^/]*\.ya?ml)$")


def gh(*args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def commits(repo):
    head = gh("-i", f"repos/{repo}/commits?author={ME}&per_page=1")
    last = re.search(r'page=(\d+)>; rel="last"', head)
    return int(last.group(1)) if last else head.count('"sha"') and 1


def scan(repo):
    n = commits(repo)
    if not n:
        return repo, 0, {}, ""
    langs = json.loads(gh(f"repos/{repo}/languages") or "{}")
    tree = gh(f"repos/{repo}/git/trees/HEAD?recursive=1", "--jq", ".tree[].path")
    text = tree
    for path in [p for p in tree.splitlines() if MANIFEST.search(p) and "node_modules" not in p][:15]:
        text += gh(f"repos/{repo}/contents/{path}", "-H", "Accept: application/vnd.github.raw")
    return repo, n, langs, text


repos = gh("--paginate", "user/repos?per_page=100&affiliation=owner,collaborator,organization_member",
           "--jq", ".[].full_name").split()
with ThreadPoolExecutor(8) as pool:
    results = list(pool.map(scan, repos))

langs, tools, owners = collections.Counter(), collections.Counter(), collections.Counter()
for repo, n, lang, text in results:
    owners[repo.split("/")[0]] += n
    total = sum(lang.values()) or 1
    for k, v in lang.items():
        langs[k] += n * v / total
    for t, rx in TOOLS.items():
        if n and re.search(rx, text, re.I | re.M):
            tools[t] += n

all_commits = sum(owners.values())
print(f"{all_commits} commits in {sum(1 for r in results if r[1])} of {len(repos)} repos\n")
print("by owner:", ", ".join(f"{k} {v}" for k, v in owners.most_common()), "\n")
print("languages (weighted by your commits):")
for k, v in langs.most_common(10):
    print(f"  {k:12} {v / sum(langs.values()) * 100:5.1f}%")  # repos with no detected language are left out
print("\ntools (commits in repos that use them):")
for k, v in tools.most_common(25):
    print(f"  {k:16} {v}")
