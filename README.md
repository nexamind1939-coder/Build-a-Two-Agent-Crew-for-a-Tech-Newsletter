# Build a Two-Agent Crew for a Tech Newsletter
1. Problem Statement Yesterday one agent worked alone. Today two work in a line. Build a CrewAI crew with a Researcher that can search the web using SerperDevTool and a Writer that cannot search at all. The Researcher finds today's top 3 tech news stories; the Writer turns them into a 5-line newsletter. The tasks run sequentially, and the second only works if you hand it the first's output.

## How it works

All code is in `news_crew.py`.

### 1. The big idea

Two agents work in a line, like a small newsroom:

```
Researcher (can search the web)  →  notes on 3 stories  →  Writer (cannot search)  →  5-line newsletter
```

Each agent does one job. The Researcher gathers facts and the Writer only writes. Keeping them apart makes each one more reliable.

### 2. Loading the keys

```python
load_dotenv()
for key in ("OPENAI_API_KEY", "SERPER_API_KEY"):
    if not os.environ.get(key):
        sys.exit(f"{key} is not set. ...")
```

- `load_dotenv()` copies the lines in a local `.env` file into the environment. The code then reads the keys from environment variables.
- If either key is missing, the script stops with a clear message, instead of failing later with a confusing error.
- `.env` is listed in `.gitignore`, so the keys never go to GitHub.

### 3. The search tool

```python
search = SerperDevTool(search_type="news", n_results=10)
```

Serper is a Google Search API. Setting `search_type="news"` makes it search Google News, so results are recent articles with dates and sources rather than old web pages. That matters because the task asks for *today's* stories.

### 4. The two agents

Each agent has three parts that shape how the model behaves, plus its tools:

| Part | What it does | Researcher | Writer |
|---|---|---|---|
| `role` | Its job title | Tech News Researcher | Tech Newsletter Writer |
| `goal` | What it's trying to achieve | Find today's 3 most important tech stories | Turn notes into exactly 5 lines |
| `backstory` | Personality and habits | Careful, uses only real search results, never invents links | Writes for busy readers, works only from the notes |
| `tools` | What it can use | `[search]` | none |

**Why the Writer has no tools:** if it could search, it might start researching again instead of writing. Without tools, it can only work with what the Researcher hands it.

### 5. The two tasks

**Task 1 (`find`)** goes to the Researcher:
- The `description` says to search for today's tech news and pick 3 different stories. `{today}` is filled in with the real date when the crew runs, so the searches include it (for example "December 18 2026").
- The `expected_output` asks for a fixed format: 3 numbered entries, each with Headline, Source, Date, Summary and URL. Notes in a fixed format are easy for the Writer to read.

**Task 2 (`write`)** goes to the Writer:
- The `description` says to write one line per story and one "why it matters" line, using only the notes.
- The `expected_output` spells out exactly 5 lines: a title, 3 numbered stories and "Why it matters". This is what "5 lines" means in this project.

### 6. The hand-off (the most important line)

```python
write = Task(..., agent=writer, context=[find])
```

In a sequential crew, the second task does **not** automatically see the first task's result. `context=[find]` tells CrewAI to take the Researcher's output and paste it into the Writer's prompt. Without this line, the Writer would be asked to summarise 3 stories it never received.

### 7. The crew

```python
crew = Crew(agents=[researcher, writer], tasks=[find, write],
            process=Process.sequential, verbose=True)
result = crew.kickoff(inputs={"today": today})
```

- `Process.sequential` runs the tasks in list order: `find` first, then `write`.
- `verbose=True` prints each step, so the log shows the search queries, the Researcher's notes and the Writer's output.
- `kickoff(inputs={"today": today})` starts the run and fills `{today}` into the task text.

### 8. What happens in a run

1. The Researcher reads its task and calls the search tool 2 or 3 times with queries like "technology news December 18 2026".
2. It picks 3 stories and writes them in the requested format.
3. CrewAI passes those notes to the Writer through `context`.
4. The Writer turns them into the 5-line newsletter, which is printed at the end.

Stories can differ between two runs on the same day because the model chooses its own search wording each time. On another day, the news itself changes.

## Run it

```powershell
pip install "crewai[tools]"
$env:OPENAI_API_KEY="your-openai-key"
$env:SERPER_API_KEY="your-serper-key"   # free key from https://serper.dev
$env:MODEL="openai/gpt-4o-mini"         # optional
python news_crew.py
```

Or put the same three keys in a `.env` file next to `news_crew.py` (`KEY=value`, one per line). The script loads it into the environment at startup, and `.env` is git-ignored.

Expected output shape:

```
Tech in 5 lines
1. <first story, one line>
2. <second story, one line>
3. <third story, one line>
Why it matters: <one line>
```

## Sample runs (`openai/gpt-4o-mini`)

### Run 1: December 18, 2026

The Researcher ran 3 Serper news searches and picked 3 stories dated that day. The Writer turned them into:

```
Tech in 5 lines
1. Tech stocks surge as AI optimism returns, boosted by Nvidia's soaring share prices.
2. NeuroNOS merges with Univo, guided by two Nobel laureates, impacting tech and biotech sectors.
3. Trump Media & Technology's merger with Tae Technologies is set to finalize today, highlighting active tech mergers.
Why it matters: These developments reflect renewed confidence in tech innovation and strategic partnerships shaping the industry's future.
```

### Run 2: December 18, 2026 (same day, later)

The Researcher searched with different wording this time, so two of the three stories changed. The Nvidia story appeared in both runs.

```
Tech in 5 lines
1. Wolfspeed's stock surged after a $600 million collaboration announcement with Micron, landing on the NYSE top gainers list.
2. The tech sector rebounded as Nvidia shares soared, fueled by renewed optimism about artificial intelligence advancements.
3. Allstate is grappling with a persistent AI cyberattack affecting three operational functions since mid-November.
Why it matters: Together, these stories highlight the volatile nature of tech investments and the ongoing cybersecurity challenges in the industry.
```

### Run 3: December 18, 2026 (same day, later)

The Researcher ran 3 searches (general tech news, AI news and big tech news). The Nvidia story appeared again, NeuroNOS came back from Run 1, and the Hitachi story was new.

```
Tech in 5 lines
1. NeuroNOS merges with Univo, advancing Israel's biotech sector under guidance from two Nobel laureates.
2. AI optimism fuels a tech stock rally, with Nvidia's shares experiencing significant gains.
3. Hitachi boosts its AI capabilities by acquiring developer DeepX.
Why it matters: These developments highlight a surge in biotech and AI, signaling a transformative period for tech investments.
```
