import asyncio
import click
import sys
from client.llm_client import LLMClient
from agent.agent import Agent
from agent.events import AgentEvent, AgentEventType
from ui.tui import TUI, get_console

console = get_console()

class CLI:
    def __init__(self):
        self.agent: Agent | None = None
        self.tui = TUI(console)
    
    async def run_single(self, message) -> str | None:
        async with Agent() as agent:
            self.agent = agent
            return await self._process_message(message)
            
    async def _process_message(self, message: str) -> str | None:
        if not self.agent:
            return None
        
        final_response = None
        
        async for event in self.run(message):
            if event.type == AgentEventType.TEXT_DELTA:
                content = event.data.get("content", "")
                self.tui.stream_assistant_delta(content)
            
            elif event.type == AgentEventType.AGENT_END:
                final_response = event.data.get("response")

            elif event.type == AgentEventType.AGENT_ERROR:
                console.print(event.data.get("error"), style="error")
                return None

        console.print()
        return final_response

@click.command()
@click.argument("prompt", required=False)
def main(
    prompt: str | None = None,
):
    cli = CLI()
    client = LLMClient()
    # messages = [{
    #     "role": "user", "content": prompt
    # }]
    if prompt:
        result = asyncio.run(cli.run_single(prompt))
        if result is None:
            sys.exit(1)
 

main()