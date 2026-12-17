# Build a Two-Agent Crew for a Tech Newsletter
1. Problem Statement Yesterday one agent worked alone. Today two work in a line. Build a CrewAI crew with a Researcher that can search the web using SerperDevTool and a Writer that cannot search at all. The Researcher finds today's top 3 tech news stories; the Writer turns them into a 5-line newsletter. The tasks run sequentially, and the second only works if you hand it the first's output.

## How it works

All code is in `news_crew.py`.

| Agent | Tools | Task |
|---|---|---|
| Tech News Researcher | `SerperDevTool` (news search) | Find today's top 3 tech stories and return them as 3 numbered blocks (headline, source, date, summary, URL) |
| Tech Newsletter Writer | none | Turn those 3 stories into a 5-line newsletter |

- **Hand-over:** the Writer's task sets `context=[find]`, so CrewAI passes the Researcher's output into the Writer's prompt. Without it the Writer would get nothing.
- **Why the Writer has no tools:** a Writer that can search would go and research again instead of writing.
- **What "5 lines" means:** a title line, three numbered story lines, and one "Why it matters" line. The Writer's `expected_output` says so.
- The tasks run in order with `process=Process.sequential`, and `verbose=True` is set on both agents and the crew.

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
