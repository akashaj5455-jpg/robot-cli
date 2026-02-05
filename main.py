import os
import sys
from dotenv import load_dotenv, set_key, find_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown
from agent import RobotAgent

# Load environment variables
load_dotenv()

console = Console()

def save_api_key(key):
    """Save API key to .env file"""
    env_file = find_dotenv()
    if not env_file:
        env_file = ".env"
    
    set_key(env_file, "OPENROUTER_API_KEY", key)
    os.environ["OPENROUTER_API_KEY"] = key
    console.print(f"[dim]Key saved to {env_file}[/dim]")

def main():
    console.print(Panel.fit(
        "[bold green]🤖 Robot CLI Agent[/bold green]\n"
        "I can help you manage your files. Type 'exit' to quit.",
        title="Welcome",
        border_style="green"
    ))
    
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        console.print("[yellow]⚠️  Warning: OPENROUTER_API_KEY not found in environment.[/yellow]")
        key = Prompt.ask("Please enter your OpenRouter API Key", password=True)
        save_api_key(key)
        
    try:
        robot = RobotAgent()
    except Exception as e:
        console.print(f"[bold red]Failed to initialize agent:[/bold red] {e}")
        return
    
    while True:
        console.print()
        user_input = Prompt.ask("[bold blue]➤ Command[/bold blue]")
        
        if user_input.lower() in ["exit", "quit"]:
            console.print("[green]Goodbye![/green] 👋")
            break
            
        if not user_input.strip():
            continue
            
        with console.status("[bold green]Thinking...[/bold green]", spinner="dots"):
            try:
                result = robot.process_command(user_input)
            except PermissionError as e:
                console.print(f"\n[bold red]🔐 {e}[/bold red]")
                console.print("[yellow]It seems your API Key is invalid or expired.[/yellow]")
                key = Prompt.ask("Please enter a new OpenRouter API Key", password=True)
                save_api_key(key)
                
                # Update the client with the new key (since client reads from env in __init__, we might need to re-init or set it manually)
                # But RobotAgent inits LLMClient once. We should update the robot's LLM client key.
                robot.llm.api_key = key
                
                console.print("[green]Key updated. Retrying...[/green]")
                try:
                    result = robot.process_command(user_input)
                except Exception as retry_e:
                     result = f"Error processing command after retry: {retry_e}"

            except Exception as e:
                result = f"Error processing command: {e}"
            
        console.print(Panel(
            result,
            title="Result",
            border_style="blue",
            expand=False
        ))

if __name__ == "__main__":
    main()
