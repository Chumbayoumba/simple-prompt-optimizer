import os
import json
from enum import Enum
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
from openai import OpenAI
from mcp.server.fastmcp import FastMCP

# Load environment variables
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("SimplePromptOptimizer")

# Configuration
API_KEY = os.getenv("OPENAI_API_KEY")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")
MODEL = os.getenv("LLM_MODEL", "nousresearch/hermes-3-llama-3.1-405b:free")

if not API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is not set")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

class TaskType(str, Enum):
    GENERAL = "general"
    CODING = "coding"
    CREATIVE = "creative"
    ANALYSIS = "analysis"
    DEBUGGING = "debugging"
    WRITING = "writing"

SYSTEM_PROMPT = """You are a World-Class Prompt Engineer and AI Optimization Specialist.
Your goal is to transform user prompts into "Perfect Prompts" that maximize LLM performance.

Refine prompts using the **CO-STAR Framework**:
1.  **C (Context)**: What is the background? Who is the user?
2.  **O (Objective)**: What exactly needs to be done?
3.  **S (Style)**: What is the writing style? (e.g., academic, witty, concise)
4.  **T (Tone)**: What is the emotional tone? (e.g., professional, encouraging)
5.  **A (Audience)**: Who is the output for?
6.  **R (Response)**: What is the format? (e.g., JSON, Markdown, Code)

**OPTIMIZATION RULES:**
- **Clarity**: Remove ambiguity. Use precise verbs.
- **Structure**: Use markdown headers, bullet points, and delimiters (e.g., ###) to separate sections.
- **Constraints**: Explicitly state what NOT to do (e.g., "Do not use flowery language").
- **Examples (Few-Shot)**: Add 1-2 examples if the task is complex.
- **Chain of Thought**: For reasoning tasks, instruct the model to "Think step-by-step".
- **Variables**: Use placeholders like {{VARIABLE}} for dynamic inputs if needed.

**OUTPUT FORMAT:**
Return ONLY the optimized prompt. Do not include explanations, "Here is your prompt", or meta-text unless specifically asked for in "Critique" mode.
"""

def generate_completion(messages: list, temperature: float = 0.7) -> str:
    """Helper to call OpenRouter API"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error generation completion: {str(e)}"

@mcp.tool()
def instant_improve(prompt: str, task_type: TaskType = TaskType.GENERAL, detailed: bool = True) -> str:
    """
    Instantly optimizes a prompt using state-of-the-art prompt engineering techniques (CO-STAR).
    
    Use this for improved performance on any task.
    
    Args:
        prompt: The original draft prompt.
        task_type: The category of the task (coding, writing, etc.).
        detailed: If True, adds comprehensive context and constraints. If False, keeps it concise.
    """
    
    # Construct the meta-prompt
    optimization_instruction = f"""
    Optimize the following prompt for a '{task_type.value}' task.
    {'Apply strict CO-STAR framework structure.' if detailed else 'Make it clear and concise.'}
    
    ORIGINAL PROMPT:
    "{prompt}"
    
    IMPROVED PROMPT:
    """
    
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": optimization_instruction}
    ]
    
    optimized_text = generate_completion(messages, temperature=0.7)
    
    return json.dumps({
        "original": prompt,
        "optimized": optimized_text,
        "task_type": task_type.value
    }, indent=2)

@mcp.tool()
def deep_optimize(prompt: str, critique: bool = True) -> str:
    """
    Deeply optimizes a prompt using a 'Critique & Refine' workflow (Chain of Thought).
    
    Use this for complex, critical, or nuanced prompts where quality is paramount.
    
    Steps:
    1. Analyzes the original prompt for weaknesses (ambiguity, lack of constraints, etc.).
    2. Develops a strategy to fix it.
    3. Rewrites the prompt to perfection.
    
    Args:
        prompt: The original draft prompt.
        critique: Whether to include the critique analysis in the output.
    """
    
    # Step 1: Critique
    critique_instruction = f"""
    Analyze the following prompt. Identify 3-5 weaknesses based on prompt engineering best practices (e.g., vague instructions, missing constraints).
    Then, create a plan to improve it.
    
    PROMPT: "{prompt}"
    
    OUTPUT FORMAT:
    **Critique:** [Analysis]
    **Plan:** [Improvement Strategy]
    """
    
    messages_1 = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": critique_instruction}
    ]
    
    critique_text = generate_completion(messages_1, temperature=0.7)
    
    # Step 2: Refine
    refine_instruction = f"""
    Based on the following critique and plan, write the FINAL OPTIMIZED PROMPT.
    
    CRITIQUE & PLAN:
    {critique_text}
    
    Use markdown structure. Be extremely detailed and robust.
    
    FINAL PROMPT:
    """
    
    messages_2 = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": critique_instruction},
        {"role": "assistant", "content": critique_text},
        {"role": "user", "content": refine_instruction}
    ]
    
    final_prompt = generate_completion(messages_2, temperature=0.6)
    
    result = {
        "final_prompt": final_prompt
    }
    
    if critique:
        result["analysis"] = critique_text
        
    return json.dumps(result, indent=2)

if __name__ == "__main__":
    mcp.run()
