"""Two-agent CrewAI crew: a Researcher finds today's top 3 tech stories on the
web, and a Writer turns them into a 5-line newsletter.

Needs these environment variables (never hard-code them):
    OPENAI_API_KEY  your OpenAI key
    SERPER_API_KEY  your free key from https://serper.dev
    MODEL           optional, e.g. openai/gpt-4o-mini
They can also go in a .env file next to this script (it is git-ignored).

Design decisions:
- Hand-over: the Writer's task lists the Researcher's task in `context=[find]`,
  so CrewAI injects the Researcher's output into the Writer's prompt.
- Clean input for the Writer: the Researcher must return exactly 3 numbered
  blocks with fixed fields (headline, source, date, summary, URL).
- "5 lines" means: a title line, three numbered story lines, and one
  "Why it matters" line.
"""

import os
import sys
from datetime import date

from crewai import Agent, Crew, Process, Task
from crewai_tools import SerperDevTool
from dotenv import load_dotenv

# Copy any keys from a local .env file (git-ignored) into the environment.
# Keys already set in the shell take precedence.
load_dotenv()

for key in ("OPENAI_API_KEY", "SERPER_API_KEY"):
    if not os.environ.get(key):
        sys.exit(f"{key} is not set. Set it in your environment and try again.")

today = date.today().strftime("%B %d, %Y")

# Serper's news search returns recent articles with their dates and sources.
# SerperDevTool reads SERPER_API_KEY from the environment by itself.
search = SerperDevTool(search_type="news", n_results=10)

researcher = Agent(
    role="Tech News Researcher",
    goal="Find the three most important technology news stories published today.",
    backstory=(
        "You are a newsroom researcher on the technology desk. Every morning "
        "you scan the news for what happened in tech in the last 24 hours. "
        "You only report stories you actually found in search results, you "
        "prefer reputable outlets, and you never invent details, dates or links."
    ),
    tools=[search],
    verbose=True,
)

writer = Agent(
    role="Tech Newsletter Writer",
    goal="Turn research notes into a punchy newsletter of exactly five lines.",
    backstory=(
        "You write a daily tech newsletter for busy readers who give it ten "
        "seconds. You work only from the research notes you are handed, you "
        "do not do your own research, and you cut every unnecessary word."
    ),
    # No tools: the Writer must write from the Researcher's notes, not search again.
    verbose=True,
)

find = Task(
    description=(
        "Today is {today}. Search the web for today's top technology news "
        "(AI, big tech, chips, software, startups, cybersecurity and similar). "
        "Run a few searches, then pick the 3 most significant stories that "
        "were published today or in the last 24 hours. Pick 3 different "
        "stories, not 3 articles about the same event."
    ),
    expected_output=(
        "Exactly 3 numbered blocks and nothing else, in this format:\n"
        "1. Headline: <the story's headline>\n"
        "   Source: <publication name>\n"
        "   Date: <publication date>\n"
        "   Summary: <one or two plain sentences on what happened>\n"
        "   URL: <link to the article>\n"
        "Then blocks 2 and 3 in the same format."
    ),
    agent=researcher,
)

write = Task(
    description=(
        "Using only the 3 stories from the research notes, write today's "
        "newsletter. Summarise each story in a single line of at most 20 "
        "words. Then write one line on why these stories matter together. "
        "Do not add any story that is not in the notes."
    ),
    expected_output=(
        "Exactly 5 lines, with no blank lines, markdown, intro or sign-off:\n"
        "Tech in 5 lines\n"
        "1. <first story, one line>\n"
        "2. <second story, one line>\n"
        "3. <third story, one line>\n"
        "Why it matters: <one line>"
    ),
    agent=writer,
    context=[find],  # hand the Researcher's output to the Writer
)

crew = Crew(
    agents=[researcher, writer],
    tasks=[find, write],
    process=Process.sequential,
    verbose=True,
)

result = crew.kickoff(inputs={"today": today})
print()
print(result)
