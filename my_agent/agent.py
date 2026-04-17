from strands import Agent, tool
from strands_tools import calculator, http_request

# Optional: define a custom tool
@tool
def greet(name: str) -> str:
    """Greet a user by name.
    
    Args:
        name: The user's name
    """
    return f"Hello, {name}!"

# Create the agent (defaults to Bedrock Claude 4 Sonnet)
agent = Agent(
    tools=[calculator, http_request, greet],
    system_prompt="You are a helpful assistant."
)

# Run it
response = agent("What is 42 * 7?")
print(response)
