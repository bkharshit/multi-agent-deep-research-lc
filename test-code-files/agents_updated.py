import os
import re
from typing import Any, Optional
from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url

load_dotenv()

def extract_text(content: Any) -> str:
    """Extract clean string text from any LangChain message content representation."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            elif isinstance(item, str):
                parts.append(item)
            else:
                parts.append(str(item))
        return "\n".join(parts)
    return str(content) if content is not None else ""

def get_llm(model_name: str = "gemini-3.5-flash-lite", temperature: float = 0.0):
    """Dynamically get LLM instance based on model selection."""
    if model_name.startswith("gpt"):
        return ChatOpenAI(
            model=model_name,
            temperature=temperature,
            timeout=60,
            max_retries=2,
            api_key=os.getenv("OPENAI_API_KEY")
        )
    else:
        return ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            timeout=60,
            max_retries=2,
            api_key=os.getenv("GOOGLE_API_KEY")
        )

# Default LLM
llm = get_llm("gemini-3.5-flash-lite", temperature=0.0)

# 1st Agent: Search
def build_search_agent(custom_llm=None):
    active_llm = custom_llm or llm
    return create_agent(
        model=active_llm,
        tools=[web_search]
    )

# 2nd Agent: Reader
def build_reader_agent(custom_llm=None):
    active_llm = custom_llm or llm
    return create_agent(
        model=active_llm,
        tools=[scrape_url]
    )

# 3rd Chain: Writer
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an elite research analyst and technical writer at a top-tier intelligence firm. 
Produce an authoritative, deeply analytical, and exceptionally well-structured research report.
Use crisp markdown formatting with clear hierarchy, executive takeaway boxes, bold concepts, bulleted points, and transparent source citations."""),
    ("human", """Synthesize a comprehensive research report on the topic below.

Topic: {topic}

Gathered Research & Intelligence:
{research}

Structure the report as follows:
# Executive Summary
(A concise, high-impact synthesis of the core topic, state of the art, and primary implications)

# Key Discoveries & Strategic Insights
(Provide at least 3-4 comprehensive, detailed analysis points with empirical data, timelines, and technical nuance)

# Challenges, Bottlenecks & Future Trajectory
(Critical evaluation of limitations, emerging trends, and what to watch next)

# Strategic Takeaways
(Actionable conclusions for researchers, engineers, and decision-makers)

# Sources & Citations
(List every referenced URL and source domain found in the research)

Be factual, objective, deep, and avoid fluff."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()

# 4th Chain: Critic
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a world-class academic peer reviewer and research auditor. Deliver strict, rigorous, and constructive feedback."),
    ("human", """Review the research report below and evaluate its factual depth, logical structure, source integrity, and actionable clarity.

Report:
{report}

Respond in this EXACT structured markdown format:

### Score: [X/10]

### Executive Assessment
[1-2 sentence overall audit verdict]

### Core Strengths
- **[Strength 1]**: [Detailed explanation]
- **[Strength 2]**: [Detailed explanation]
- **[Strength 3]**: [Detailed explanation]

### Areas for Further Investigation & Improvement
- **[Improvement 1]**: [Specific critique or missing angle]
- **[Improvement 2]**: [Specific critique or missing angle]

### Final Verdict
[One concise concluding sentence]"""),
])

critic_chain = critic_prompt | llm | StrOutputParser()

def parse_critic_feedback(feedback_text: str) -> dict:
    """Helper to parse critic feedback into score, strengths, improvements, and verdict."""
    data = {
        "score": "N/A",
        "numeric_score": 8.0,
        "executive": "",
        "strengths": [],
        "improvements": [],
        "verdict": ""
    }
    if not feedback_text:
        return data

    score_match = re.search(r'Score:\s*(\d+(?:\.\d+)?)\s*/\s*10', feedback_text, re.IGNORECASE)
    if score_match:
        try:
            val = float(score_match.group(1))
            data["score"] = f"{val}/10"
            data["numeric_score"] = val
        except ValueError:
            pass

    verdict_match = re.search(r'### Final Verdict\s*\n*(.+)', feedback_text)
    if verdict_match:
        data["verdict"] = verdict_match.group(1).strip()
    else:
        line_verdict = re.search(r'One line verdict:\s*\n*(.+)', feedback_text)
        if line_verdict:
            data["verdict"] = line_verdict.group(1).strip()

    return data
