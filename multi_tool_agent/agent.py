from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from . import tools

browser = tools.BrowserAgent()

def navigate_to_url(url: str) -> str:
    """Navigates the browser to the specified URL."""
    return browser.navigate_to_url(url)

def scan_page() -> str:
    """Scans the current page, returning a JSON summary and a list of interactive elements with IDs."""
    return browser.scan_page_smart()

def click_element(element_id: int) -> str:
    """Clicks an interactive element identified by its ID from the last scan."""
    return browser.click_element(element_id)

def type_into_element(element_id: int, text: str) -> str:
    """Types the given text into an input element identified by its ID."""
    return browser.type_into_element(element_id, text)

def shutdown_browser() -> str:
    """Closes the browser and ends the session. Should be called when the task is complete."""
    browser.close()
    return "Browser has been shut down."





# summarization_agent = Agent(
#     name="summarization_agent",
#     model=LiteLlm(model="ollama_chat/deepseek-r1:1.5b"),
#     description=(
#         "A specialized agent that takes a long piece of text and returns a "
#         "concise, easy-to-read summary. Use this tool *after* you have "
#         "gathered all the necessary information from a webpage using other tools."
#     ),
#     instruction="You are an expert summarization engine. Create a concise summary of the provided text.",
#     tools=[], 
# )


root_agent  = Agent(
    name="interactive_browser_agent",
    model="gemini-2.5-flash",
    description=("An agent that can interact with websites like a human."),
    instruction=("""
    You are a helpful agent that can browse websites to complete a user's request.

    Follow this workflow strictly:
    1. Use `navigate_to_url` to go to a website.
    2. Use `scan_page` to see the content and interactive elements.
    3. Analyze the JSON from the scan to decide the next action.
    4. Use `click_element` or `type_into_element` to interact with the page.
    5. After every interaction, you MUST use `scan_page` again to see the result.
    6. CRITICAL: Take the extracted text and use to answer the user query.
    7. Present the summary to the user and then use the `shutdown_browser` tool to finish.
    """),
    tools=[
        navigate_to_url,
        scan_page,
        click_element,
        type_into_element,
        shutdown_browser,
    ],
    # sub_agents = [summarization_agent]
)

# root_agent = Agent(
#     name="time_agent",
#     model=LiteLlm(model="ollama_chat/qwen3:0.6b"),
#     description="Agent to retrieve the current time in a specified city.",
#     instruction="You are a helpful agent who can retrieve the current time in a specified city.",
# )