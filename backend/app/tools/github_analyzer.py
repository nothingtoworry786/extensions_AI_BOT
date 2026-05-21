"""GitHub Analyzer Tool for understanding GitHub repositories."""
from typing import Any, Dict, Optional, List
import httpx
from app.tools.base import BaseTool, ToolParameter


class GitHubAnalyzerTool(BaseTool):
    name: str = "github_analyzer"
    description: str = "Analyze GitHub repositories - get info, readme, structure, and file contents"
    parameters = [
        ToolParameter(name="repo_url", type="string", description="Full GitHub repository URL", required=True),
        ToolParameter(name="action", type="string", description="Action: 'info', 'readme', 'structure', 'file'", default="info"),
        ToolParameter(name="file_path", type="string", description="File path within repo (for 'file' action)", default=None),
    ]
    required_params = ["repo_url"]

    async def execute(self, **kwargs) -> Dict[str, Any]:
        repo_url = kwargs.get("repo_url", "")
        action = kwargs.get("action", "info")
        file_path = kwargs.get("file_path")

        owner, repo = self._parse_repo_url(repo_url)
        if not owner or not repo:
            return {"error": "Invalid GitHub repository URL"}

        headers = {"Accept": "application/vnd.github.v3+json"}

        async with httpx.AsyncClient(timeout=15.0, headers=headers) as client:
            try:
                if action == "info":
                    return await self._get_repo_info(client, owner, repo)
                elif action == "readme":
                    return await self._get_readme(client, owner, repo)
                elif action == "structure":
                    return await self._get_structure(client, owner, repo)
                elif action == "file":
                    if not file_path:
                        return {"error": "file_path required for 'file' action"}
                    return await self._get_file(client, owner, repo, file_path)
                else:
                    return {"error": f"Unknown action: {action}"}
            except httpx.HTTPStatusError as e:
                return {
                    "error": f"GitHub API error: {e.response.status_code}",
                    "repo": f"{owner}/{repo}",
                }
            except Exception as e:
                return {"error": str(e), "repo": f"{owner}/{repo}"}

    def _parse_repo_url(self, url: str) -> tuple[Optional[str], Optional[str]]:
        """Parse GitHub URL to get owner and repo name."""
        import re
        patterns = [
            r'github\.com\/([^\/]+)\/([^\/\?#]+)',
            r'^([^\/]+)\/([^\/]+)$',
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1), match.group(2).replace('.git', '')
        return None, None

    async def _get_repo_info(self, client: httpx.AsyncClient, owner: str, repo: str) -> Dict:
        response = await client.get(f"https://api.github.com/repos/{owner}/{repo}")
        response.raise_for_status()
        data = response.json()
        return {
            "name": data.get("full_name"),
            "description": data.get("description"),
            "language": data.get("language"),
            "stars": data.get("stargazers_count"),
            "forks": data.get("forks_count"),
            "topics": data.get("topics", []),
            "license": data.get("license", {}).get("spdx_id"),
            "open_issues": data.get("open_issues_count"),
            "last_updated": data.get("updated_at"),
        }

    async def _get_readme(self, client: httpx.AsyncClient, owner: str, repo: str) -> Dict:
        response = await client.get(f"https://api.github.com/repos/{owner}/{repo}/readme")
        response.raise_for_status()
        data = response.json()
        import base64
        content = base64.b64decode(data.get("content", "")).decode("utf-8")
        return {
            "name": data.get("name"),
            "content": content[:5000] + "..." if len(content) > 5000 else content,
            "size": len(content),
        }

    async def _get_structure(self, client: httpx.AsyncClient, owner: str, repo: str) -> Dict:
        response = await client.get(f"https://api.github.com/repos/{owner}/{repo}/git/trees/main?recursive=1")
        if response.status_code == 404:
            response = await client.get(f"https://api.github.com/repos/{owner}/{repo}/git/trees/master?recursive=1")
        response.raise_for_status()
        data = response.json()
        
        files = [item["path"] for item in data.get("tree", []) if item["type"] == "blob"]
        dirs = list(set(item["path"].split("/")[0] for item in data.get("tree", []) if "/" in item["path"]))
        
        return {
            "repo": f"{owner}/{repo}",
            "total_files": len(files),
            "directories": sorted(set(dirs)),
            "files": files[:50],  # First 50 files
        }

    async def _get_file(self, client: httpx.AsyncClient, owner: str, repo: str, file_path: str) -> Dict:
        response = await client.get(f"https://api.github.com/repos/{owner}/{repo}/contents/{file_path}")
        response.raise_for_status()
        data = response.json()
        import base64
        content = base64.b64decode(data.get("content", "")).decode("utf-8")
        return {
            "path": file_path,
            "content": content[:5000] + "..." if len(content) > 5000 else content,
            "size": data.get("size"),
        }
