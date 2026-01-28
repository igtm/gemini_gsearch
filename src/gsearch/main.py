import click
import sys
import httpx
from .auth import AuthManager
from .client import GeminiClient

@click.command()
@click.argument("prompt")
@click.option("--model", "-m", default="gemini-3-flash-preview", help="Gemini model to use")
@click.option("--no-stream", is_flag=True, help="Disable streaming output")
def main(prompt, model, no_stream):
    """Simple Gemini Search CLI using Google Search Retrieval."""
    try:
        auth_mgr = AuthManager()
        http_client = auth_mgr.get_authenticated_client()
        client = GeminiClient(http_client)

        # Load project ID (usually cached in gmn, but here we fetch it)
        # In a real tool, we might want to cache this in ~/.gemini/pysearch_cache.json
        project_id = client.load_code_assist()
        
        if not project_id:
            click.echo("Error: Could not retrieve Cloud AI Companion Project ID. Make sure you have access.", err=True)
            sys.exit(1)

        if no_stream:
            response = client.search(prompt, model=model, project_id=project_id)
            # Basic parsing of response
            candidates = response.get("response", {}).get("candidates", [])
            for candidate in candidates:
                for part in candidate.get("content", {}).get("parts", []):
                    if "text" in part:
                        click.echo(part["text"])
        else:
            for chunk in client.search_stream(prompt, model=model, project_id=project_id):
                candidates = chunk.get("response", {}).get("candidates", [])
                for candidate in candidates:
                    for part in candidate.get("content", {}).get("parts", []):
                        if "text" in part:
                            click.echo(part["text"], nl=False)
            click.echo() # final newline

    except httpx.HTTPStatusError as e:
        click.echo(f"API Error ({e.response.status_code}): {e.response.text}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
